from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from properties.models import Property
from properties.sheet_config import (
    SHEET_KEYS,
    SHEET_CONFIGS,
    normalize_sheet_key,
    get_sheet_config,
    format_property_row
)

@login_required
def dashboard_view(request):
    # 8-Sheet selection (defaults to 'portfolio')
    raw_sheet = request.GET.get('sheet') or request.GET.get('stage') or 'portfolio'
    current_sheet = normalize_sheet_key(raw_sheet)
    sheet_config = get_sheet_config(current_sheet)

    q_llc = request.GET.get('q_llc', '').strip()
    q_addr = request.GET.get('q_addr', '').strip()
    q_crew = request.GET.get('q_crew', '').strip()
    q_general = request.GET.get('q', '').strip()
    sort_param = request.GET.get('sort', 'PropertyID').strip()
    status_filter = request.GET.get('status', 'active').strip().lower()

    # Base active/deleted filter
    if status_filter == 'deleted':
        queryset = Property.objects.filter(is_deleted=True)
    elif status_filter == 'all':
        queryset = Property.objects.all()
    else:
        status_filter = 'active'
        queryset = Property.objects.filter(is_deleted=False)

    # Filter by sheet stage - each sheet displays strictly its own data records independently
    queryset = queryset.filter(stage_status=current_sheet)

    # Apply search filters
    if q_llc:
        queryset = queryset.filter(llc_name__icontains=q_llc)
    if q_addr:
        queryset = queryset.filter(property_address__icontains=q_addr)
    if q_crew:
        queryset = queryset.filter(crew_name__icontains=q_crew)
    if q_general:
        queryset = queryset.filter(
            Q(llc_name__icontains=q_general) |
            Q(property_address__icontains=q_general) |
            Q(crew_name__icontains=q_general) |
            Q(seller__icontains=q_general) |
            Q(lender__icontains=q_general) |
            Q(buy_title__icontains=q_general) |
            Q(sell_title__icontains=q_general) |
            Q(rehab_type__icontains=q_general) |
            Q(status__icontains=q_general) |
            Q(ready_for_rehab_status__icontains=q_general) |
            Q(rehab_status__icontains=q_general)
        ).distinct()

    # Determine allowed sorting fields
    allowed_sort_fields = ['PropertyID', '-PropertyID', 'sno', '-sno', 'id', '-id']
    for col in sheet_config['columns']:
        f = col['field']
        allowed_sort_fields.extend([f, f"-{f}"])

    if sort_param not in allowed_sort_fields:
        sort_param = 'PropertyID'

    effective_sort = sort_param
    if effective_sort in ['sno', 'id']:
        effective_sort = 'PropertyID'
    elif effective_sort in ['-sno', '-id']:
        effective_sort = '-PropertyID'

    if effective_sort.lstrip('-') != 'PropertyID':
        queryset = queryset.order_by(effective_sort, 'PropertyID')
    else:
        queryset = queryset.order_by(effective_sort)

    queryset = queryset.select_related('updated_by')

    # Paginate (25 properties per page for easier viewing)
    paginator = Paginator(queryset, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Format property rows for exact sheet layout
    formatted_rows = [format_property_row(p, sheet_config) for p in page_obj]

    # Dynamic counts for all 8 Excel sheets independently
    active_props = Property.objects.filter(is_deleted=False)
    sheet_counts = {}
    for k in SHEET_KEYS:
        sheet_counts[k] = active_props.filter(stage_status=k).count()
    total_active_properties = active_props.count()

    # Build navigation items for the 8 sheets
    sheet_nav_items = []
    for k in SHEET_KEYS:
        cfg = SHEET_CONFIGS[k]
        sheet_nav_items.append({
            'key': k,
            'name': cfg['name'],
            'count': sheet_counts.get(k, 0),
            'is_active': (k == current_sheet),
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
    for col in sheet_config['columns']:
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
        'sheet_config': sheet_config,
        'sheet_name': sheet_config['name'],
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
