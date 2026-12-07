"""
Sheet configuration definitions for the 8 Excel sheets from 'CR Master 2026_updated.xlsx'.
Provides the exact Excel column headers, column order, field mappings, column widths, and alignments.
"""

SHEET_KEYS = [
    'portfolio',
    'buy_pending',
    'ready_for_rehab',
    'rehab',
    'active',
    'sale_pending',
    'sold',
    # 'asis_active',
    # 'asis_pending',
]

SHEET_CONFIGS = {
    'portfolio': {
        'key': 'portfolio',
        'name': 'Portfolio',
        'columns': [
            {'header': 'PropertyID', 'field': 'PropertyID', 'type': 'id', 'width': 16, 'align': 'center'},
            {'header': 'LLCName', 'field': 'llc_name', 'type': 'text', 'width': 20, 'align': 'center'},
            {'header': 'PropertyAddress', 'field': 'property_address', 'type': 'address', 'width': 48, 'align': 'left'},
            {'header': 'BuyDate', 'field': 'buy_date', 'type': 'date', 'width': 13, 'align': 'center'},
            {'header': 'BuyTitle', 'field': 'buy_title', 'type': 'text', 'width': 14, 'align': 'left'},
            {'header': 'SellTitle', 'field': 'sell_title', 'type': 'text', 'width': 14, 'align': 'left'},
            {'header': 'Seller', 'field': 'seller', 'type': 'text', 'width': 14, 'align': 'left'},
            {'header': 'Lender', 'field': 'lender', 'type': 'text', 'width': 12, 'align': 'center'},
            {'header': 'Status', 'field': 'status', 'type': 'text', 'width': 16, 'align': 'center'},
            {'header': 'BuyPrice', 'field': 'price', 'type': 'currency', 'width': 18, 'align': 'right'},
            {'header': 'Xprice', 'field': 'x_price', 'type': 'currency', 'width': 16, 'align': 'right'},
            {'header': 'ARV', 'field': 'arv', 'type': 'arv', 'width': 13, 'align': 'right'},
            {'header': 'Lending', 'field': 'lending', 'type': 'currency', 'width': 13, 'align': 'right'},
            {'header': 'BuyerPart', 'field': 'buyer_part', 'type': 'currency', 'width': 13, 'align': 'right'},
            {'header': 'LenderPart', 'field': 'lender_part', 'type': 'currency', 'width': 13, 'align': 'right'},
            {'header': 'SaleDate', 'field': 'sell_date', 'type': 'date', 'width': 13, 'align': 'center'},
            {'header': 'SalePrice', 'field': 'sale_price', 'type': 'currency', 'width': 18, 'align': 'right'},
            {'header': 'Crew', 'field': 'Crew', 'type': 'text', 'width': 18, 'align': 'left'},
            {'header': 'RehabBudget', 'field': 'RehabBudget', 'type': 'currency', 'width': 16, 'align': 'right'},
            {'header': 'SellerProceeds', 'field': 'SellerProceeds', 'type': 'currency', 'width': 16, 'align': 'right'},
        ],
        'form_fields': [
            'property_address', 'llc_name', 'buy_date', 'buy_title', 'sell_title',
            'seller', 'lender', 'status', 'price', 'x_price', 'arv', 'lending',
            'buyer_part', 'lender_part', 'sell_date', 'sale_price',
            'Crew', 'RehabBudget', 'SellerProceeds'
        ],
        'field_labels': {
            'PropertyID': 'PropertyID',
            'llc_name': 'LLCName',
            'property_address': 'PropertyAddress',
            'buy_date': 'BuyDate',
            'buy_title': 'BuyTitle',
            'sell_title': 'SellTitle',
            'seller': 'Seller',
            'lender': 'Lender',
            'status': 'Status',
            'price': 'BuyPrice',
            'sale_price': 'SalePrice',
            'sell_date': 'SaleDate',
            'x_price': 'Xprice',
            'arv': 'ARV',
            'lending': 'Lending',
            'buyer_part': 'BuyerPart',
            'lender_part': 'LenderPart',
            'Crew': 'Crew',
            'RehabBudget': 'RehabBudget',
            'SellerProceeds': 'SellerProceeds',
        }
    },
    'buy_pending': {
        'key': 'buy_pending',
        'name': 'Buy Pending',
        'columns': [
            {'header': 'PropertyID', 'field': 'PropertyID', 'type': 'id', 'width': 14, 'align': 'center'},
            {'header': 'Property Address', 'field': 'property_address', 'type': 'address', 'width': 41, 'align': 'left'},
            {'header': 'Status', 'field': 'status', 'type': 'text', 'width': 16, 'align': 'center'},
            {'header': 'Buy Date', 'field': 'buy_date', 'type': 'date', 'width': 13, 'align': 'center'},
            {'header': 'Buy Title', 'field': 'buy_title', 'type': 'text', 'width': 12, 'align': 'left'},
            {'header': 'Seller', 'field': 'seller', 'type': 'text', 'width': 17, 'align': 'left'},
            {'header': 'Lender', 'field': 'lender', 'type': 'text', 'width': 11, 'align': 'center'},
            {'header': 'LLC Name', 'field': 'llc_name', 'type': 'text', 'width': 11, 'align': 'center'},
            {'header': 'Buy Price', 'field': 'price', 'type': 'currency', 'width': 16, 'align': 'right'},
            {'header': 'Lender Part', 'field': 'lender_part', 'type': 'currency', 'width': 16, 'align': 'right'},
            {'header': 'Buyer Part', 'field': 'buyer_part', 'type': 'currency', 'width': 17, 'align': 'right'},
            {'header': 'ARV', 'field': 'arv', 'type': 'arv', 'width': 14, 'align': 'right'},
        ],
        'form_fields': [
            'property_address', 'status', 'buy_date', 'buy_title', 'seller', 'lender',
            'llc_name', 'price', 'lender_part', 'buyer_part', 'arv'
        ],
        'field_labels': {
            'property_address': 'Property Address',
            'status': 'Status',
            'buy_date': 'Buy Date',
            'buy_title': 'Buy Title',
            'seller': 'Seller',
            'lender': 'Lender',
            'llc_name': 'LLC Name',
            'price': 'Buy Price',
            'lender_part': 'Lender Part',
            'buyer_part': 'Buyer Part',
            'arv': 'ARV',
        }
    },
    'ready_for_rehab': {
        'key': 'ready_for_rehab',
        'name': 'Ready For Rehab',
        'columns': [
            {'header': 'PropertyID', 'field': 'PropertyID', 'type': 'id', 'width': 14, 'align': 'center'},
            {'header': 'Property Address', 'field': 'property_address', 'type': 'address', 'width': 47, 'align': 'left'},
            {'header': 'Status', 'field': 'status', 'type': 'text', 'width': 16, 'align': 'center'},
            {'header': 'Buy Date', 'field': 'buy_date', 'type': 'date', 'width': 13, 'align': 'center'},
            {'header': 'Buy Title', 'field': 'buy_title', 'type': 'text', 'width': 11, 'align': 'left'},
            {'header': 'Seller', 'field': 'seller', 'type': 'text', 'width': 29, 'align': 'left'},
            {'header': 'Lender', 'field': 'lender', 'type': 'text', 'width': 11, 'align': 'center'},
            {'header': 'LLC Name', 'field': 'llc_name', 'type': 'text', 'width': 11, 'align': 'center'},
            {'header': 'Buy Price', 'field': 'price', 'type': 'currency', 'width': 16, 'align': 'right'},
            {'header': 'Sale Date', 'field': 'sell_date', 'type': 'date', 'width': 15, 'align': 'center'},
            {'header': 'Sale Price', 'field': 'sale_price', 'type': 'currency', 'width': 13, 'align': 'right'},
            {'header': 'Rehab Budget', 'field': 'rehab_cost', 'type': 'currency', 'width': 15, 'align': 'right'},
            {'header': 'ARV', 'field': 'arv', 'type': 'arv', 'width': 11, 'align': 'right'},
        ],
        'form_fields': [
            'property_address', 'status', 'buy_date', 'buy_title', 'seller',
            'lender', 'llc_name', 'price', 'sell_date', 'sale_price', 'RehabBudget', 'arv'
        ],
        'field_labels': {
            'PropertyID': 'PropertyID',
            'property_address': 'Property Address',
            'status': 'Status',
            'ready_for_rehab_status': 'Status',
            'buy_date': 'Buy Date',
            'buy_title': 'Buy Title',
            'seller': 'Seller',
            'lender': 'Lender',
            'llc_name': 'LLC Name',
            'price': 'Buy Price',
            'sell_date': 'Sale Date',
            'sale_price': 'Sale Price',
            'rehab_cost': 'Rehab Budget',
            'RehabBudget': 'Rehab Budget',
            'arv': 'ARV',
        }
    },
    'rehab': {
        'key': 'rehab',
        'name': 'Rehab',
        'columns': [
            {'header': 'PropertyID', 'field': 'PropertyID', 'type': 'id', 'width': 14, 'align': 'center'},
            {'header': 'Crew Name', 'field': 'crew_name', 'type': 'text', 'width': 14, 'align': 'left'},
            {'header': 'Property Address', 'field': 'property_address', 'type': 'address', 'width': 47, 'align': 'left'},
            {'header': 'Status', 'field': 'status', 'type': 'text', 'width': 18, 'align': 'center'},
            {'header': 'Buy Date', 'field': 'buy_date', 'type': 'date', 'width': 13, 'align': 'center'},
            {'header': 'Buy Title', 'field': 'buy_title', 'type': 'text', 'width': 11, 'align': 'left'},
            {'header': 'Seller', 'field': 'seller', 'type': 'text', 'width': 12, 'align': 'left'},
            {'header': 'Lender', 'field': 'lender', 'type': 'text', 'width': 12, 'align': 'center'},
            {'header': 'LLC Name', 'field': 'llc_name', 'type': 'text', 'width': 11, 'align': 'center'},
            {'header': 'Buy Price', 'field': 'price', 'type': 'currency', 'width': 16, 'align': 'right'},
            {'header': 'Sale Date', 'field': 'sell_date', 'type': 'date', 'width': 15, 'align': 'center'},
            {'header': 'Sale Price', 'field': 'sale_price', 'type': 'currency', 'width': 11, 'align': 'right'},
            {'header': 'Rehab Budget', 'field': 'rehab_cost', 'type': 'currency', 'width': 15, 'align': 'right'},
            {'header': 'ARV', 'field': 'arv', 'type': 'arv', 'width': 15, 'align': 'center'},
        ],
        'form_fields': [
            'Crew', 'property_address', 'status', 'buy_date', 'buy_title', 'seller',
            'lender', 'llc_name', 'price', 'sell_date', 'sale_price', 'RehabBudget', 'arv'
        ],
        'field_labels': {
            'crew_name': 'Crew Name',
            'Crew': 'Crew Name',
            'property_address': 'Property Address',
            'status': 'Status',
            'rehab_status': 'Status',
            'buy_date': 'Buy Date',
            'buy_title': 'Buy Title',
            'seller': 'Seller',
            'lender': 'Lender',
            'llc_name': 'LLC Name',
            'price': 'Buy Price',
            'sell_date': 'Sale Date',
            'sale_price': 'Sale Price',
            'rehab_cost': 'Rehab Budget',
            'RehabBudget': 'Rehab Budget',
            'arv': 'ARV',
        }
    },
    'close_to_finish': {
        'key': 'close_to_finish',
        'name': 'Close To Finish',
        'columns': [
            {'header': 'PropertyID', 'field': 'PropertyID', 'type': 'id', 'width': 14, 'align': 'center'},
            {'header': 'Property Address', 'field': 'property_address', 'type': 'address', 'width': 47, 'align': 'left'},
            {'header': 'Status', 'field': 'status', 'type': 'text', 'width': 16, 'align': 'center'},
            {'header': 'Buy Date', 'field': 'buy_date', 'type': 'date', 'width': 13, 'align': 'center'},
            {'header': 'Buy Title', 'field': 'buy_title', 'type': 'text', 'width': 12, 'align': 'left'},
            {'header': 'Seller', 'field': 'seller', 'type': 'text', 'width': 10, 'align': 'left'},
            {'header': 'Lender', 'field': 'lender', 'type': 'text', 'width': 12, 'align': 'center'},
            {'header': 'LLC Name', 'field': 'llc_name', 'type': 'text', 'width': 11, 'align': 'center'},
            {'header': 'Price', 'field': 'price', 'type': 'currency', 'width': 16, 'align': 'right'},
            {'header': 'List Price', 'field': 'list_price', 'type': 'currency', 'width': 15, 'align': 'right'},
            {'header': 'Sale Date', 'field': 'sell_date', 'type': 'date', 'width': 11, 'align': 'center'},
            {'header': 'Rehab Budget', 'field': 'rehab_cost', 'type': 'currency', 'width': 15, 'align': 'right'},
            {'header': 'ARV', 'field': 'arv', 'type': 'arv', 'width': 11, 'align': 'right'},
        ],
        'form_fields': [
            'property_address', 'status', 'buy_date', 'buy_title', 'seller', 'lender',
            'llc_name', 'price', 'sell_date', 'arv'
        ],
        'field_labels': {
            'property_address': 'Property Address',
            'status': 'Status',
            'buy_date': 'Buy Date',
            'buy_title': 'Buy Title',
            'seller': 'Seller',
            'lender': 'Lender',
            'llc_name': 'LLC Name',
            'price': 'Price',
            'list_price': 'List Price',
            'sell_date': 'Sale Date',
            'rehab_cost': 'Rehab Budget',
            'arv': 'ARV',
        }
    },
    'active': {
        'key': 'active',
        'name': 'Active',
        'columns': [
            {'header': 'PropertyID', 'field': 'PropertyID', 'type': 'id', 'width': 14, 'align': 'center'},
            {'header': 'Property Address', 'field': 'property_address', 'type': 'address', 'width': 43, 'align': 'left'},
            {'header': 'Status', 'field': 'status', 'type': 'text', 'width': 16, 'align': 'center'},
            {'header': 'Buy Date', 'field': 'buy_date', 'type': 'date', 'width': 12, 'align': 'center'},
            {'header': 'Buy Title', 'field': 'buy_title', 'type': 'text', 'width': 12, 'align': 'left'},
            {'header': 'Seller', 'field': 'seller', 'type': 'text', 'width': 12, 'align': 'left'},
            {'header': 'Lender', 'field': 'lender', 'type': 'text', 'width': 12, 'align': 'center'},
            {'header': 'LLC Name', 'field': 'llc_name', 'type': 'text', 'width': 11, 'align': 'center'},
            {'header': 'Buy Price', 'field': 'price', 'type': 'currency', 'width': 16, 'align': 'right'},
            {'header': 'Sale Price', 'field': 'sale_price', 'type': 'currency', 'width': 13, 'align': 'right'},
            {'header': 'Sell Date', 'field': 'sell_date', 'type': 'date', 'width': 13, 'align': 'center'},
            {'header': 'Rehab Budget', 'field': 'rehab_cost', 'type': 'currency', 'width': 14, 'align': 'right'},
            {'header': 'ARV', 'field': 'arv', 'type': 'arv', 'width': 10, 'align': 'center'},
        ],
        'form_fields': [
            'property_address', 'status', 'buy_date', 'buy_title', 'seller', 'lender',
            'llc_name', 'price', 'sale_price', 'sell_date', 'RehabBudget', 'arv'
        ],
        'field_labels': {
            'property_address': 'Property Address',
            'status': 'Status',
            'buy_date': 'Buy Date',
            'buy_title': 'Buy Title',
            'seller': 'Seller',
            'lender': 'Lender',
            'llc_name': 'LLC Name',
            'price': 'Buy Price',
            'sale_price': 'Sale Price',
            'sell_date': 'Sell Date',
            'rehab_cost': 'Rehab Budget',
            'RehabBudget': 'Rehab Budget',
            'arv': 'ARV',
        }
    },
    'sale_pending': {
        'key': 'sale_pending',
        'name': 'Sale Pending',
        'columns': [
            {'header': 'PropertyID', 'field': 'PropertyID', 'type': 'id', 'width': 14, 'align': 'center'},
            {'header': 'Property Address', 'field': 'property_address', 'type': 'address', 'width': 46, 'align': 'left'},
            {'header': 'Status', 'field': 'status', 'type': 'text', 'width': 16, 'align': 'center'},
            {'header': 'Buy Date', 'field': 'buy_date', 'type': 'date', 'width': 12, 'align': 'left'},
            {'header': 'Buy Title', 'field': 'buy_title', 'type': 'text', 'width': 12, 'align': 'left'},
            {'header': 'Seller', 'field': 'seller', 'type': 'text', 'width': 10, 'align': 'left'},
            {'header': 'Lender', 'field': 'lender', 'type': 'text', 'width': 11, 'align': 'center'},
            {'header': 'LLC Name', 'field': 'llc_name', 'type': 'text', 'width': 11, 'align': 'center'},
            {'header': 'Buy Price', 'field': 'price', 'type': 'currency', 'width': 16, 'align': 'right'},
            {'header': 'Sale Price', 'field': 'sale_price', 'type': 'currency', 'width': 16, 'align': 'right'},
            {'header': 'Sell Date', 'field': 'sell_date', 'type': 'date', 'width': 13, 'align': 'left'},
            {'header': 'Rehab Budget', 'field': 'rehab_cost', 'type': 'currency', 'width': 15, 'align': 'right'},
            {'header': 'ARV', 'field': 'arv', 'type': 'arv', 'width': 12, 'align': 'right'},
        ],
        'form_fields': [
            'property_address', 'status', 'buy_date', 'buy_title', 'seller', 'lender',
            'llc_name', 'price', 'sale_price', 'sell_date', 'RehabBudget', 'arv'
        ],
        'field_labels': {
            'property_address': 'Property Address',
            'status': 'Status',
            'buy_date': 'Buy Date',
            'buy_title': 'Buy Title',
            'seller': 'Seller',
            'lender': 'Lender',
            'llc_name': 'LLC Name',
            'price': 'Buy Price',
            'sale_price': 'Sale Price',
            'sell_date': 'Sell Date',
            'rehab_cost': 'Rehab Budget',
            'RehabBudget': 'Rehab Budget',
            'arv': 'ARV',
        }
    },
    'sold': {
        'key': 'sold',
        'name': 'Sold',
        'columns': [
            {'header': 'PropertyID', 'field': 'PropertyID', 'type': 'id', 'width': 14, 'align': 'center'},
            {'header': 'Property Address', 'field': 'property_address', 'type': 'address', 'width': 44, 'align': 'left'},
            {'header': 'Status', 'field': 'status', 'type': 'text', 'width': 16, 'align': 'center'},
            {'header': 'Buy Date', 'field': 'buy_date', 'type': 'date', 'width': 12, 'align': 'left'},
            {'header': 'Buy Title', 'field': 'buy_title', 'type': 'text', 'width': 11, 'align': 'left'},
            {'header': 'Seller', 'field': 'seller', 'type': 'text', 'width': 8, 'align': 'left'},
            {'header': 'Lender', 'field': 'lender', 'type': 'text', 'width': 12, 'align': 'center'},
            {'header': 'LLC Name', 'field': 'llc_name', 'type': 'text', 'width': 11, 'align': 'center'},
            {'header': 'Price', 'field': 'price', 'type': 'currency', 'width': 18, 'align': 'right'},
            {'header': 'Sale Price', 'field': 'sale_price', 'type': 'currency', 'width': 13, 'align': 'right'},
            {'header': 'Sell Date', 'field': 'sell_date', 'type': 'date', 'width': 12, 'align': 'left'},
        ],
        'form_fields': [
            'property_address', 'status', 'buy_date', 'buy_title', 'seller', 'lender',
            'llc_name', 'price', 'sale_price', 'sell_date'
        ],
        'field_labels': {
            'property_address': 'Property Address',
            'status': 'Status',
            'buy_date': 'Buy Date',
            'buy_title': 'Buy Title',
            'seller': 'Seller',
            'lender': 'Lender',
            'llc_name': 'LLC Name',
            'price': 'Price',
            'sale_price': 'Sale Price',
            'sell_date': 'Sell Date',
        }
    },
    'asis_active': {
        'key': 'asis_active',
        'name': 'ASIS Active',
        'columns': [
            {'header': 'PropertyID', 'field': 'PropertyID', 'type': 'id', 'width': 14, 'align': 'center'},
            {'header': 'LLC Name', 'field': 'llc_name', 'type': 'text', 'width': 18, 'align': 'center'},
            {'header': 'Property Address', 'field': 'property_address', 'type': 'address', 'width': 44, 'align': 'left'},
            {'header': 'Buy Date', 'field': 'buy_date', 'type': 'date', 'width': 13, 'align': 'center'},
            {'header': 'Buy Title', 'field': 'buy_title', 'type': 'text', 'width': 12, 'align': 'left'},
            {'header': 'Sell Title', 'field': 'sell_title', 'type': 'text', 'width': 12, 'align': 'left'},
            {'header': 'Seller', 'field': 'seller', 'type': 'text', 'width': 16, 'align': 'left'},
            {'header': 'Lender', 'field': 'lender', 'type': 'text', 'width': 12, 'align': 'center'},
            {'header': 'Status', 'field': 'status', 'type': 'text', 'width': 16, 'align': 'center'},
            {'header': 'Buy Price', 'field': 'price', 'type': 'currency', 'width': 16, 'align': 'right'},
            {'header': 'ARV', 'field': 'arv', 'type': 'arv', 'width': 12, 'align': 'right'},
            {'header': 'Lending', 'field': 'lending', 'type': 'currency', 'width': 14, 'align': 'right'},
            {'header': 'Buyer Part', 'field': 'buyer_part', 'type': 'currency', 'width': 14, 'align': 'right'},
            {'header': 'Lender Part', 'field': 'lender_part', 'type': 'currency', 'width': 14, 'align': 'right'},
            {'header': 'Sale Price', 'field': 'sale_price', 'type': 'currency', 'width': 16, 'align': 'right'},
            {'header': 'Sell Date', 'field': 'sell_date', 'type': 'date', 'width': 13, 'align': 'center'},
        ],
        'form_fields': [
            'llc_name', 'property_address', 'buy_date', 'buy_title', 'sell_title',
            'seller', 'lender', 'status', 'price', 'arv', 'lending',
            'buyer_part', 'lender_part', 'sale_price', 'sell_date'
        ],
        'field_labels': {
            'llc_name': 'LLC Name',
            'property_address': 'Property Address',
            'buy_date': 'Buy Date',
            'buy_title': 'Buy Title',
            'sell_title': 'Sell Title',
            'seller': 'Seller',
            'lender': 'Lender',
            'status': 'Status',
            'price': 'Buy Price',
            'arv': 'ARV',
            'lending': 'Lending',
            'buyer_part': 'Buyer Part',
            'lender_part': 'Lender Part',
            'sale_price': 'Sale Price',
            'sell_date': 'Sell Date',
        }
    },
    'asis_pending': {
        'key': 'asis_pending',
        'name': 'ASIS Pending',
        'columns': [
            {'header': 'PropertyID', 'field': 'PropertyID', 'type': 'id', 'width': 14, 'align': 'center'},
            {'header': 'LLC Name', 'field': 'llc_name', 'type': 'text', 'width': 18, 'align': 'center'},
            {'header': 'Property Address', 'field': 'property_address', 'type': 'address', 'width': 44, 'align': 'left'},
            {'header': 'Buy Date', 'field': 'buy_date', 'type': 'date', 'width': 13, 'align': 'center'},
            {'header': 'Buy Title', 'field': 'buy_title', 'type': 'text', 'width': 12, 'align': 'left'},
            {'header': 'Sell Title', 'field': 'sell_title', 'type': 'text', 'width': 12, 'align': 'left'},
            {'header': 'Seller', 'field': 'seller', 'type': 'text', 'width': 16, 'align': 'left'},
            {'header': 'Lender', 'field': 'lender', 'type': 'text', 'width': 12, 'align': 'center'},
            {'header': 'Status', 'field': 'status', 'type': 'text', 'width': 16, 'align': 'center'},
            {'header': 'Buy Price', 'field': 'price', 'type': 'currency', 'width': 16, 'align': 'right'},
            {'header': 'ARV', 'field': 'arv', 'type': 'arv', 'width': 12, 'align': 'right'},
            {'header': 'Lending', 'field': 'lending', 'type': 'currency', 'width': 14, 'align': 'right'},
            {'header': 'Buyer Part', 'field': 'buyer_part', 'type': 'currency', 'width': 14, 'align': 'right'},
            {'header': 'Lender Part', 'field': 'lender_part', 'type': 'currency', 'width': 14, 'align': 'right'},
            {'header': 'Sale Price', 'field': 'sale_price', 'type': 'currency', 'width': 16, 'align': 'right'},
            {'header': 'Sell Date', 'field': 'sell_date', 'type': 'date', 'width': 13, 'align': 'center'},
        ],
        'form_fields': [
            'llc_name', 'property_address', 'buy_date', 'buy_title', 'sell_title',
            'seller', 'lender', 'status', 'price', 'arv', 'lending',
            'buyer_part', 'lender_part', 'sale_price', 'sell_date'
        ],
        'field_labels': {
            'llc_name': 'LLC Name',
            'property_address': 'Property Address',
            'buy_date': 'Buy Date',
            'buy_title': 'Buy Title',
            'sell_title': 'Sell Title',
            'seller': 'Seller',
            'lender': 'Lender',
            'status': 'Status',
            'price': 'Buy Price',
            'arv': 'ARV',
            'lending': 'Lending',
            'buyer_part': 'Buyer Part',
            'lender_part': 'Lender Part',
            'sale_price': 'Sale Price',
            'sell_date': 'Sell Date',
        }
    }
}


SUBCATEGORIES_BY_SHEET = {
    'ready_for_rehab': [
        {'key': 'ready_for_rehab_decision_pending', 'name': 'Decision Pending', 'status_values': ['Decision Pending', 'Ready for Rehab Decision Pending', 'Ready for Rehab_Decision Pending', 'Ready to Rehab_Decision Pending', 'ReadyToRehab_Decision Pending']},
        {'key': 'ready_for_rehab_seller_occupied', 'name': 'Seller Occupied', 'status_values': ['Seller Occupied', 'Ready for Rehab Seller Occupied', 'Ready for Rehab_Seller Occupied', 'Ready to Rehab_Seller Occupied', 'ReadyToRehab_Seller Occupied']},
        {'key': 'ready_for_rehab_touch_ups_ready', 'name': 'Touch-Ups Ready', 'status_values': ['Touch-Ups Ready', 'Ready for Rehab Touch-Ups Ready', 'Ready for Rehab_Touch-Ups Ready', 'Ready to Rehab_Touch-Ups Ready', 'ReadyToRehab_Touch-Ups Ready']},
        {'key': 'ready_for_rehab_asis_ready', 'name': 'ASIS Ready', 'status_values': ['ASIS Ready', 'Ready for Rehab ASIS Ready', 'Ready for Rehab_ASIS Ready', 'Ready to Rehab_ASIS Ready', 'ReadyToRehab_ASIS Ready']},
        {'key': 'ready_for_rehab_full_rehab_ready', 'name': 'Full Rehab Ready', 'status_values': ['Full Rehab Ready', 'Ready for Rehab Full Rehab Ready', 'Ready for Rehab_Full Rehab Ready', 'Ready to Rehab_Full Rehab Ready', 'ReadyToRehab_Full Rehab Ready']},
    ],
    'rehab': [
        {'key': 'rehab_full_rehab', 'name': 'Rehab Full Rehab', 'status_values': ['Rehab Full Rehab', 'Rehab_Full Rehab']},
        {'key': 'rehab_touch_ups', 'name': 'Rehab Touch-Ups', 'status_values': ['Rehab Touch-Ups', 'Rehab_Touch-Ups']},
        {'key': 'rehab_asis', 'name': 'Rehab ASIS', 'status_values': ['Rehab ASIS', 'Rehab_ASIS']},
    ],
    'active': [
        {'key': 'active_full_rehab', 'name': 'Active Full Rehab', 'status_values': ['Active Full Rehab', 'Active_Full Rehab']},
        {'key': 'active_touch_ups', 'name': 'Active Touch-Ups', 'status_values': ['Active Touch-Ups', 'Active_Touch-Ups']},
        {'key': 'active_move_in_ready_coming_soon', 'name': 'Active Move-In Ready Coming Soon', 'status_values': ['Active Move-In Ready Coming Soon', 'Active_Move-In Ready Coming Soon']},
        {'key': 'active_asis', 'name': 'Active ASIS', 'status_values': ['Active ASIS', 'Active_ASIS']},
        {'key': 'active_as_is_coming_soon', 'name': 'Active AS-IS Coming Soon', 'status_values': ['Active AS-IS Coming Soon', 'Active_AS-IS Coming Soon']},
    ],
    'sold': [
        {'key': 'sold_rehab', 'name': 'Sold Rehab', 'status_values': ['Sold Rehab', 'Sold_Rehab']},
        {'key': 'sold_touch_ups', 'name': 'Sold Touch-Ups', 'status_values': ['Sold Touch-Ups', 'Sold_Touch-Ups']},
        {'key': 'sold_asis', 'name': 'Sold ASIS', 'status_values': ['Sold ASIS', 'Sold_ASIS']},
    ],
    'sale_pending': [
        {'key': 'sale_pending_rehab', 'name': 'Sale Pending Rehab', 'status_values': ['Sale Pending Rehab', 'Sale Pending_Rehab']},
        {'key': 'sale_pending_touch_ups', 'name': 'Sale Pending Touch-Ups', 'status_values': ['Sale Pending Touch-Ups', 'Sale Pending_Touch-Ups']},
        {'key': 'sale_pending_asis', 'name': 'Sale Pending ASIS', 'status_values': ['Sale Pending ASIS', 'Sale Pending_ASIS']},
    ],
}

SUBCATEGORY_MAP = {}
for _sheet_key, _subs in SUBCATEGORIES_BY_SHEET.items():
    for _sub in _subs:
        _clean_name = _sub['name'].replace('_', ' ')
        SUBCATEGORY_MAP[_sub['key']] = {
            **_sub,
            'name': _clean_name,
            'sheet_key': _sheet_key,
            'full_name': _clean_name,
        }


def get_valid_sheet_key(key):
    """Normalize a sheet key or slug to a valid SHEET_CONFIGS key. Returns None if invalid."""
    if not key:
        return None
    normalized = key.strip().lower().replace('-', '_').replace(' ', '_')
    if normalized in SHEET_CONFIGS:
        return normalized
    for k in SHEET_CONFIGS:
        if normalized == k:
            return k
    return None


def normalize_sheet_key(key):
    """Normalize a sheet key or slug to a valid SHEET_CONFIGS key. Defaults to 'portfolio'."""
    valid = get_valid_sheet_key(key)
    return valid if valid else 'portfolio'


def get_sheet_config(key):
    """Return the configuration dict for the given sheet key, falling back to 'portfolio'."""
    normalized = normalize_sheet_key(key)
    return SHEET_CONFIGS[normalized]


def format_property_row(prop, sheet_config):
    """
    Format a Property instance into a list of cell dicts corresponding
    exactly to the sheet's configured columns.
    Gracefully handles missing or unmapped model fields without crashing.
    """
    cells = []
    for col in sheet_config['columns']:
        f = col['field']
        val = getattr(prop, f, None)

        # Fallback for status if field is legacy ready_for_rehab_status or rehab_status
        if (val is None or val == '') and f in ('ready_for_rehab_status', 'rehab_status'):
            val = getattr(prop, 'status', None)

        formatted = ""
        is_null = (val is None or val == '')
        
        if is_null:
            formatted = "-"
        elif col['type'] == 'currency':
            try:
                formatted = f"${float(val):,.2f}"
            except (ValueError, TypeError):
                formatted = str(val)
        elif col['type'] == 'arv':
            # ARV can be '230K', or numeric
            try:
                numeric_val = float(str(val).replace('$', '').replace(',', '').strip())
                formatted = f"${numeric_val:,.2f}"
            except (ValueError, TypeError):
                formatted = str(val)
        elif col['type'] == 'date':
            try:
                formatted = val.strftime('%m/%d/%Y')
            except Exception:
                formatted = str(val)
        elif col['type'] == 'id':
            formatted = str(val)
        else:
            formatted = str(val)
        
        cells.append({
            'header': col['header'],
            'field': col['field'],
            'type': col['type'],
            'value': formatted,
            'raw_value': val,
            'is_null': is_null,
            'width': col.get('width', 15),
            'align': col.get('align', 'left'),
            'is_address': (col['type'] == 'address'),
        })
    return {
        'PropertyID': getattr(prop, 'PropertyID', getattr(prop, 'pk', None)),
        'sno': getattr(prop, 'PropertyID', getattr(prop, 'pk', None)),
        'pk': getattr(prop, 'pk', getattr(prop, 'PropertyID', None)),
        'prop': prop,
        'is_deleted': getattr(prop, 'is_deleted', False),
        'cells': cells,
    }
