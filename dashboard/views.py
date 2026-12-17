from django.shortcuts import render
from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from properties.models import Property
from properties.sheet_config import (
    SHEET_KEYS,
    SHEET_CONFIGS,
    SUBCATEGORIES_BY_SHEET,
    SUBCATEGORY_MAP,
    normalize_sheet_key,
    get_valid_sheet_key,
    get_sheet_config,
    format_property_row
)

# Mapping between sheet keys and existing Status column values in REAL_ESTATE_PORTFOLIO
SHEET_STATUS_MAP = {
    'portfolio': None,  # Full portfolio contains all records
    'buy_pending': ['Buy Pending', 'buy pending', 'buy_pending'],
    'ready_for_rehab': ['ReadyToRehab', 'Ready for Rehab', 'Ready to Rehab', 'ready_for_rehab'],
    'rehab': ['Rehab', 'rehab'],
    'close_to_finish': ['CloseToFinish', 'Close to Finish', 'Close To Finish', 'close_to_finish'],
    'active': ['Active', 'active'],
    'sale_pending': ['Sale Pending', 'sale pending', 'sale_pending'],
    'sold': ['Sold', 'sold'],
    'asis_active': ['ASIS Active', 'Asis Active', 'asis active', 'asis_active'],
    'asis_pending': ['ASIS Pending', 'Asis Pending', 'asis pending', 'asis_pending'],
}


def _build_sheet_status_q(sheet_key):
    """Build case-insensitive Q filter for a sheet; for sheets with subcategories, include only subcategory statuses."""
    mapped_statuses = SHEET_STATUS_MAP.get(sheet_key)
    if mapped_statuses is None:
        return None
    subcategories = SUBCATEGORIES_BY_SHEET.get(sheet_key, [])
    if subcategories:
        all_values = []
        for sub in subcategories:
            all_values.extend(sub.get('status_values', []))
    else:
        all_values = list(mapped_statuses)
    q_filter = Q()
    for val in all_values:
        q_filter |= Q(status__iexact=val)
    return q_filter


@login_required
def dashboard_view(request, subcategory=None):
    # Subcategory selection overrides sheet key to its parent main category
    raw_subcategory = (subcategory or request.GET.get('subcategory') or '').strip()
    is_admin = getattr(request.user, 'is_admin_role', False)

    if not is_admin:
        if raw_subcategory:
            return HttpResponseForbidden("You do not have permission to access this page.")
        raw_sheet_input = (request.GET.get('sheet') or request.GET.get('stage') or '').strip()
        if raw_sheet_input and get_valid_sheet_key(raw_sheet_input) != 'portfolio':
            return HttpResponseForbidden("You do not have permission to access this page.")
        if request.GET.get('status', 'active').strip().lower() == 'deleted':
            return HttpResponseForbidden("You do not have permission to access this page.")

    sub_config = SUBCATEGORY_MAP.get(raw_subcategory)
    current_subcategory = raw_subcategory if sub_config else None

    if sub_config:
        current_sheet = sub_config['sheet_key']
    else:
        raw_sheet = request.GET.get('sheet') or request.GET.get('stage') or 'portfolio'
        current_sheet = normalize_sheet_key(raw_sheet)

    sheet_config = get_sheet_config(current_sheet)
    effective_sheet_config = sheet_config

    q_llc = request.GET.get('q_llc', '').strip()
    q_addr = request.GET.get('q_addr', '').strip()
    q_crew = request.GET.get('q_crew', '').strip()
    q_general = request.GET.get('q', '').strip()
    sort_param = request.GET.get('sort', 'PropertyID').strip()
    status_filter = request.GET.get('status', 'active').strip().lower()

    # Base active/deleted filter (is_deleted column removed from production schema)
    if status_filter == 'deleted':
        queryset = Property.objects.none()
    elif status_filter == 'all':
        queryset = Property.objects.all()
    else:
        status_filter = 'active'
        queryset = Property.objects.all()

    # Filter by subcategory using existing Status column or main sheet status mapping (including subcategories)
    if sub_config:
        q_sub = Q()
        for val in sub_config['status_values']:
            q_sub |= Q(status__iexact=val)
        queryset = queryset.filter(q_sub)
    else:
        q_sheet = _build_sheet_status_q(current_sheet)
        if q_sheet is not None:
            queryset = queryset.filter(q_sheet)

    # Apply search filters using existing Property model fields
    if q_llc:
        queryset = queryset.filter(llc_name__icontains=q_llc)
    if q_addr:
        queryset = queryset.filter(property_address__icontains=q_addr)
    if q_crew:
        queryset = queryset.filter(Crew__icontains=q_crew)
    if q_general:
        queryset = queryset.filter(
            Q(llc_name__icontains=q_general) |
            Q(property_address__icontains=q_general) |
            Q(seller__icontains=q_general) |
            Q(lender__icontains=q_general) |
            Q(buy_title__icontains=q_general) |
            Q(sell_title__icontains=q_general) |
            Q(status__icontains=q_general) |
            Q(Crew__icontains=q_general)
        ).distinct()

    # Determine allowed sorting fields based on existing model fields
    valid_model_field_names = {f.name for f in Property._meta.get_fields()}
    effective_sort = sort_param
    if effective_sort in ['sno', 'id']:
        effective_sort = 'PropertyID'
    elif effective_sort in ['-sno', '-id']:
        effective_sort = '-PropertyID'

    sort_field_clean = effective_sort.lstrip('-')
    if sort_field_clean not in valid_model_field_names:
        effective_sort = 'PropertyID'
        sort_param = 'PropertyID'

    if effective_sort.lstrip('-') != 'PropertyID':
        queryset = queryset.order_by(effective_sort, 'PropertyID')
    else:
        queryset = queryset.order_by(effective_sort)

    # Paginate (25 properties per page for easier viewing)
    paginator = Paginator(queryset, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Ensure in-memory is_deleted flag is present for format_property_row compatibility
    for p in page_obj:
        if not hasattr(p, 'is_deleted'):
            p.is_deleted = False

    # Format property rows for exact sheet layout
    formatted_rows = [format_property_row(p, effective_sheet_config) for p in page_obj]

    # Dynamic counts for all sheets independently
    active_props = Property.objects.all()
    sheet_counts = {}
    for k in SHEET_KEYS:
        q_sheet = _build_sheet_status_q(k)
        if q_sheet is None:
            sheet_counts[k] = active_props.count()
        else:
            sheet_counts[k] = active_props.filter(q_sheet).count()
    total_active_properties = active_props.count()

    # Build navigation items for main categories and their subcategories (ADMIN only)
    sheet_nav_items = []
    if is_admin:
        for k in SHEET_KEYS:
            cfg = SHEET_CONFIGS[k]
            sub_items = []
            for sub in SUBCATEGORIES_BY_SHEET.get(k, []):
                q_sub = Q()
                for val in sub['status_values']:
                    q_sub |= Q(status__iexact=val)
                sub_count = active_props.filter(q_sub).count()
                sub_items.append({
                    'key': sub['key'],
                    'name': sub['name'],
                    'count': sub_count,
                    'is_active': (sub['key'] == current_subcategory),
                })
            sheet_nav_items.append({
                'key': k,
                'name': cfg['name'],
                'count': sheet_counts.get(k, 0),
                'is_active': (k == current_sheet),
                'has_active_subcategory': any(s['is_active'] for s in sub_items),
                'subcategories': sub_items,
            })

    # Sort toggle helper
    def get_toggle_sort(field):
        norm_field = 'PropertyID' if field in ['sno', 'id'] else field
        current_norm = 'PropertyID' if sort_param.lstrip('-') in ['sno', 'id'] else sort_param.lstrip('-')
        if current_norm == norm_field:
            return f"-{field}" if not sort_param.startswith('-') else field
        return field

    # Columns with sort param for header rendering
    header_columns = []
    for col in effective_sheet_config['columns']:
        f = col['field']
        is_sorted = (sort_param.lstrip('-') == f) or (f == 'PropertyID' and sort_param.lstrip('-') in ['sno', 'id', 'PropertyID'])
        header_columns.append({
            'header': col['header'],
            'field': f,
            'type': col['type'],
            'width': col.get('width', 15),
            'align': col.get('align', 'left'),
            'sort_toggle': get_toggle_sort(f),
            'is_sorted': is_sorted,
            'sort_desc': sort_param.startswith('-') if is_sorted else False,
        })

    context = {
        'current_sheet': current_sheet,
        'current_subcategory': current_subcategory,
        'sub_config': sub_config,
        'sheet_config': effective_sheet_config,
        'sheet_name': sub_config['full_name'] if sub_config else sheet_config['name'],
        'sheet_nav_items': sheet_nav_items,
        'header_columns': header_columns,
        'formatted_rows': formatted_rows,
        'page_obj': page_obj,
        'total_active_properties': total_active_properties,
        'q_llc': q_llc,
        'q_addr': q_addr,
        'q_crew': q_crew,
        'q_general': q_general,
        'sort_param': sort_param,
        'sort_propertyid_toggle': get_toggle_sort('PropertyID'),
        'sort_sno_toggle': get_toggle_sort('PropertyID'),
        'status_filter': status_filter,
    }
    return render(request, 'dashboard/index.html', context)


@login_required
def subcategory_view(request, subcategory):
    return dashboard_view(request, subcategory=subcategory)
