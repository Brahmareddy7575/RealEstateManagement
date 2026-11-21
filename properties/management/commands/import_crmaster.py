import os
import re
import datetime
from decimal import Decimal
import openpyxl

from django.core.management.base import BaseCommand
from django.conf import settings
from django.db import transaction
from properties.models import Property

SECTION_KEYWORDS = {
    'touchups', 'touch ups', 'touckups', 'asis', 'as-is', 'as is',
    'full rehab', 'seller occupy', 'seller ocupied', 'move-in ready coming soon',
    'asis - active', 'as-is coming soon', 'inspection items - carl space work',
    'inspection items'
}

def is_summary_row(row_raw):
    for c in row_raw:
        if c and isinstance(c, str) and c.strip().upper().startswith('=SUM('):
            return True
    return False

def is_section_header_or_note(addr_val, non_empty_count):
    if not addr_val:
        return True
    v = str(addr_val).strip().lower()
    if v in SECTION_KEYWORDS:
        return True
    if any(v.startswith(sk) for sk in SECTION_KEYWORDS):
        return True
    if re.search(r'\d{3}[\s\-\)]+\d{3}[\s\-]+\d{4}', v):
        return True
    if non_empty_count <= 2:
        if 'referal' in v or 'contractor' in v or 'rehab guy' in v or v == 'jimmy':
            return True
        if not re.search(r'\d', v):
            return True
    return False

def norm(addr):
    if not addr: return ''
    s = re.sub(r'[\s,\.\-#]+', ' ', str(addr).strip().lower())
    return s.strip()

def clean_decimal(val, note_list=None, field_name=""):
    if val is None or str(val).strip() == '':
        return None
    s = str(val).strip().replace('$', '').replace(',', '')
    if s.upper() == 'TBD':
        if note_list is not None:
            note_list.append(f"{field_name}: TBD")
        return None
    # Check for K suffix like 230K
    m = re.match(r'^([\d\.]+)\s*[kK]$', s)
    if m:
        try:
            return Decimal(m.group(1)) * 1000
        except Exception:
            return None
    try:
        return Decimal(s)
    except Exception:
        if note_list is not None:
            note_list.append(f"{field_name}: {val}")
        return None

def clean_date(val, note_list=None, field_name=""):
    if val is None or str(val).strip() == '':
        return None
    if isinstance(val, (datetime.datetime, datetime.date)):
        if isinstance(val, datetime.date) and not isinstance(val, datetime.datetime):
            return datetime.datetime.combine(val, datetime.time.min)
        return val
    s = str(val).strip()
    if s.upper() == 'TBD':
        if note_list is not None:
            note_list.append(f"{field_name}: TBD")
        return None
    for fmt in ['%Y-%m-%d %H:%M:%S', '%Y-%m-%d', '%m/%d/%Y', '%m-%d-%y', '%m/%d/%y']:
        try:
            return datetime.datetime.strptime(s, fmt)
        except ValueError:
            continue
    if note_list is not None:
        note_list.append(f"{field_name}: {val}")
    return None

def clean_str(val, max_len=None):
    if val is None:
        return None
    s = str(val).strip()
    if not s or s.lower() == 'none':
        return None
    if max_len and len(s) > max_len:
        s = s[:max_len]
    return s


class Command(BaseCommand):
    help = "Import property records from CR Master 2026_updated.xlsx into REAL_ESTATE_PORTFOLIO"

    def add_arguments(self, parser):
        parser.add_argument(
            '--file',
            type=str,
            default=None,
            help='Path to the Excel file'
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing property records before importing'
        )

    def handle(self, *args, **options):
        excel_path = options.get('file')
        if not excel_path:
            candidates = [
                os.path.join(settings.BASE_DIR, '..', 'CR Master 2026_updated.xlsx'),
                os.path.join(settings.BASE_DIR, 'CR Master 2026_updated.xlsx'),
                r"C:\Users\HP\Downloads\CR Master 2026_updated.xlsx",
                os.path.join(settings.BASE_DIR, '..', 'CR Master 2026(2).xlsx'),
            ]
            for c in candidates:
                if os.path.exists(c):
                    excel_path = os.path.abspath(c)
                    break

        if not excel_path or not os.path.exists(excel_path):
            self.stderr.write(self.style.ERROR(f"Excel file not found."))
            return

        self.stdout.write(self.style.SUCCESS(f"Loading Excel file: {excel_path}"))
        wb_raw = openpyxl.load_workbook(excel_path, data_only=False)
        wb_val = openpyxl.load_workbook(excel_path, data_only=True)

        if options.get('clear'):
            self.stdout.write("Clearing existing records from REAL_ESTATE_PORTFOLIO...")
            Property.objects.all().delete()

        properties_by_addr = {norm(p.property_address): p for p in Property.objects.all() if p.property_address}
        portfolio_count = 0
        other_created_count = 0
        overlap_updated_count = 0

        with transaction.atomic():
            portfolio_sheet_name = 'Portfolio' if 'Portfolio' in wb_val.sheetnames else '2026 Portfolio'
            ws_v = wb_val[portfolio_sheet_name]
            ws_r = wb_raw[portfolio_sheet_name]
            self.stdout.write(f"Processing '{portfolio_sheet_name}' sheet...")

            for r in range(2, ws_v.max_row + 1):
                row_v = [cell.value for cell in ws_v[r]]
                row_r = [cell.value for cell in ws_r[r]]
                if is_summary_row(row_r):
                    continue
                addr = row_v[2]  # Col C: PropertyAddress
                non_empty = [c for c in row_v if c is not None and str(c).strip() != '']
                if is_section_header_or_note(addr, len(non_empty)):
                    continue

                n_addr = norm(addr)
                notes_list = []

                if n_addr in properties_by_addr:
                    prop = properties_by_addr[n_addr]
                    prop.in_portfolio = True
                    prop.save()
                    overlap_updated_count += 1
                else:
                    prop = Property(
                        llc_name=clean_str(row_v[1], 100),
                        property_address=clean_str(addr, 255),
                        buy_date=clean_date(row_v[3], notes_list, "BuyDate"),
                        buy_title=clean_str(row_v[4], 50),
                        sell_title=clean_str(row_v[5], 50),
                        seller=clean_str(row_v[6], 50),
                        lender=clean_str(row_v[7], 50),
                        status=clean_str(row_v[8], 50),
                        price=clean_decimal(row_v[9], notes_list, "BuyPrice"),
                        x_price=clean_decimal(row_v[10], notes_list, "Xprice"),
                        arv=clean_str(row_v[11], 50),
                        lending=clean_decimal(row_v[12], notes_list, "Lending"),
                        buyer_part=clean_decimal(row_v[13], notes_list, "BuyerPart"),
                        lender_part=clean_decimal(row_v[14], notes_list, "LenderPart"),
                        in_portfolio=True,
                        stage_status='portfolio',
                        notes="; ".join(notes_list) if notes_list else None
                    )
                    prop.save()
                    portfolio_count += 1
                    properties_by_addr[n_addr] = prop

            self.stdout.write(f"  Processed {portfolio_sheet_name}: {portfolio_count} new properties saved.")

            # 2. Process stage sheets
            stage_sheets = [
                ('Buy Pending', 'buy_pending'),
                ('Ready for Rehab', 'ready_for_rehab'),
                ('Rehab', 'rehab'),
                ('Close To Finish', 'close_to_finish'),
                ('Active', 'active'),
                ('Sale Pending', 'sale_pending'),
                ('Sold', 'sold'),
            ]

            for sheet_name, sheet_key in stage_sheets:
                if sheet_name not in wb_val.sheetnames:
                    continue
                ws_v = wb_val[sheet_name]
                ws_r = wb_raw[sheet_name]
                sheet_props = 0

                for r in range(2, ws_v.max_row + 1):
                    row_v = [cell.value for cell in ws_v[r]]
                    row_r = [cell.value for cell in ws_r[r]]
                    if is_summary_row(row_r):
                        continue
                    addr = row_v[1]  # Col B: Address
                    non_empty = [c for c in row_v if c is not None and str(c).strip() != '']
                    if is_section_header_or_note(addr, len(non_empty)):
                        continue

                    n_addr = norm(addr)
                    notes_list = []
                    rehab_type, crew_name, price, sale_price, sell_date, list_price, rehab_cost, arv, lender_part, buyer_part = (
                        None, None, None, None, None, None, None, None, None, None
                    )

                    if sheet_key == 'buy_pending':
                        buy_date = clean_date(row_v[2], notes_list, "Buy Date")
                        buy_title = clean_str(row_v[3], 50)
                        seller = clean_str(row_v[4], 50)
                        lender = clean_str(row_v[5], 50)
                        llc_name = clean_str(row_v[6], 100)
                        price = clean_decimal(row_v[7], notes_list, "Buy Price")
                        lender_part = clean_decimal(row_v[8], notes_list, "Lender Part")
                        buyer_part = clean_decimal(row_v[9], notes_list, "Buyer Part")
                        arv = clean_str(row_v[10], 50)

                    elif sheet_key == 'ready_for_rehab':
                        rehab_type = clean_str(row_v[0], 100)
                        buy_date = clean_date(row_v[2], notes_list, "Buy Date")
                        buy_title = clean_str(row_v[3], 50)
                        seller = clean_str(row_v[4], 50)
                        lender = clean_str(row_v[5], 50)
                        llc_name = clean_str(row_v[6], 100)
                        price = clean_decimal(row_v[7], notes_list, "Buy Price")
                        sell_date = clean_date(row_v[8], notes_list, "Sale Date")
                        sale_price = clean_decimal(row_v[9], notes_list, "Sale Price")
                        rehab_cost = clean_decimal(row_v[10], notes_list, "Rehab Budget")
                        arv = clean_str(row_v[11], 50)

                    elif sheet_key == 'rehab':
                        crew_name = clean_str(row_v[0], 100)
                        buy_date = clean_date(row_v[2], notes_list, "Buy Date")
                        buy_title = clean_str(row_v[3], 50)
                        seller = clean_str(row_v[4], 50)
                        lender = clean_str(row_v[5], 50)
                        llc_name = clean_str(row_v[6], 100)
                        price = clean_decimal(row_v[7], notes_list, "Buy Price")
                        sell_date = clean_date(row_v[8], notes_list, "Sale Date")
                        sale_price = clean_decimal(row_v[9], notes_list, "Sale Price")
                        rehab_cost = clean_decimal(row_v[10], notes_list, "Rehab Budget")
                        arv = clean_str(row_v[11], 50)

                    elif sheet_key == 'close_to_finish':
                        buy_date = clean_date(row_v[2], notes_list, "Buy Date")
                        buy_title = clean_str(row_v[3], 50)
                        seller = clean_str(row_v[4], 50)
                        lender = clean_str(row_v[5], 50)
                        llc_name = clean_str(row_v[6], 100)
                        price = clean_decimal(row_v[7], notes_list, "Price")
                        list_price = clean_decimal(row_v[8], notes_list, "List Price")
                        sell_date = clean_date(row_v[9], notes_list, "Sale Date")
                        rehab_cost = clean_decimal(row_v[10], notes_list, "Rehab Budget")
                        arv = clean_str(row_v[11], 50)

                    elif sheet_key == 'active':
                        crew_name = clean_str(row_v[0], 100)
                        buy_date = clean_date(row_v[2], notes_list, "Buy Date")
                        buy_title = clean_str(row_v[3], 50)
                        seller = clean_str(row_v[4], 50)
                        lender = clean_str(row_v[5], 50)
                        llc_name = clean_str(row_v[6], 100)
                        price = clean_decimal(row_v[7], notes_list, "Buy Price")
                        sale_price = clean_decimal(row_v[8], notes_list, "Sale Price")
                        sell_date = clean_date(row_v[9], notes_list, "Sell Date")
                        rehab_cost = clean_decimal(row_v[10], notes_list, "Rehab Budget")
                        arv = clean_str(row_v[11], 50)

                    elif sheet_key == 'sale_pending':
                        crew_name = clean_str(row_v[0], 100)
                        buy_date = clean_date(row_v[2], notes_list, "Buy Date")
                        buy_title = clean_str(row_v[3], 50)
                        seller = clean_str(row_v[4], 50)
                        lender = clean_str(row_v[5], 50)
                        llc_name = clean_str(row_v[6], 100)
                        price = clean_decimal(row_v[7], notes_list, "Buy Price")
                        sale_price = clean_decimal(row_v[8], notes_list, "Sale Price")
                        sell_date = clean_date(row_v[9], notes_list, "Sell Date")
                        rehab_cost = clean_decimal(row_v[10], notes_list, "Rehab Budget")
                        arv = clean_str(row_v[11], 50)

                    elif sheet_key == 'sold':
                        crew_name = clean_str(row_v[0], 100)
                        buy_date = clean_date(row_v[2], notes_list, "Buy Date")
                        buy_title = clean_str(row_v[3], 50)
                        seller = clean_str(row_v[4], 50)
                        lender = clean_str(row_v[5], 50)
                        llc_name = clean_str(row_v[6], 100)
                        price = clean_decimal(row_v[7], notes_list, "Price")
                        sale_price = clean_decimal(row_v[8], notes_list, "Sale Price")
                        sell_date = clean_date(row_v[9], notes_list, "Sell Date")

                    if n_addr in properties_by_addr:
                        existing = properties_by_addr[n_addr]
                        existing.stage_status = sheet_key
                        if crew_name: existing.crew_name = crew_name
                        if rehab_type: existing.rehab_type = rehab_type
                        if rehab_cost is not None: existing.rehab_cost = rehab_cost
                        if sale_price is not None: existing.sale_price = sale_price
                        if sell_date is not None: existing.sell_date = sell_date
                        if list_price is not None: existing.list_price = list_price
                        if arv: existing.arv = arv
                        if notes_list:
                            existing_notes = existing.notes or ""
                            new_notes = "; ".join(notes_list)
                            existing.notes = f"{existing_notes}; {new_notes}".strip("; ")
                        existing.save()
                        overlap_updated_count += 1
                    else:
                        new_prop = Property(
                            property_address=clean_str(addr, 255),
                            llc_name=llc_name,
                            buy_date=buy_date,
                            buy_title=buy_title,
                            seller=seller,
                            lender=lender,
                            price=price,
                            lender_part=lender_part,
                            buyer_part=buyer_part,
                            arv=arv,
                            rehab_type=rehab_type,
                            crew_name=crew_name,
                            rehab_cost=rehab_cost,
                            sell_date=sell_date,
                            sale_price=sale_price,
                            list_price=list_price,
                            stage_status=sheet_key,
                            in_portfolio=False,
                            notes="; ".join(notes_list) if notes_list else None
                        )
                        new_prop.save()
                        properties_by_addr[n_addr] = new_prop
                        other_created_count += 1

                    sheet_props += 1

                self.stdout.write(f"  Processed '{sheet_name}': {sheet_props} properties")

        self.stdout.write(self.style.SUCCESS("=== IMPORT COMPLETE ==="))
        self.stdout.write(f"Portfolio properties created: {portfolio_count}")
        self.stdout.write(f"Stage sheets properties created: {other_created_count}")
        self.stdout.write(f"Overlapping properties updated: {overlap_updated_count}")
        total = Property.objects.count()
        self.stdout.write(f"Total database properties: {total}")
        if total > 0:
            min_id = Property.objects.order_by('PropertyID').first().PropertyID
            max_id = Property.objects.order_by('-PropertyID').first().PropertyID
            self.stdout.write(f"Min PropertyID: {min_id}")
            self.stdout.write(f"Max PropertyID: {max_id}")
