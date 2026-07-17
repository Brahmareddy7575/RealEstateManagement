from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from properties.models import Property
from django.core.paginator import Paginator

@login_required
def dashboard_view(request):
    q_llc = request.GET.get('q_llc', '').strip()
    q_addr = request.GET.get('q_addr', '').strip()
    sort_param = request.GET.get('sort', 'id').strip()
    
    queryset = Property.objects.all()
    
    # Apply search filters
    if q_llc:
        queryset = queryset.filter(llc_name__icontains=q_llc)
    if q_addr:
        queryset = queryset.filter(property_address__icontains=q_addr)
        
    # Validate sort parameter to prevent SQL/execution errors
    allowed_sort_fields = [
        'id', '-id',
        'llc_name', '-llc_name',
        'property_address', '-property_address',
        'buy_date', '-buy_date',
        'buy_title', '-buy_title',
        'seller', '-seller',
        'price', '-price',
        'lender', '-lender',
        'rehab_cost', '-rehab_cost',
        'sell_title', '-sell_title',
        'sale_price', '-sale_price',
        'sell_date', '-sell_date',
        'arv', '-arv',
    ]
    if sort_param not in allowed_sort_fields:
        sort_param = 'id'
        
    queryset = queryset.order_by(sort_param)
    
    # Paginate (10 properties per page)
    paginator = Paginator(queryset, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Determine sorting direction toggle for table headers
    def get_toggle_sort(field):
        return f"-{field}" if sort_param == field else field

    context = {
        'page_obj': page_obj,
        'q_llc': q_llc,
        'q_addr': q_addr,
        'sort_param': sort_param,
        'sort_id': get_toggle_sort('id'),
        'sort_llc': get_toggle_sort('llc_name'),
        'sort_addr': get_toggle_sort('property_address'),
        'sort_buy_date': get_toggle_sort('buy_date'),
        'sort_buy_title': get_toggle_sort('buy_title'),
        'sort_seller': get_toggle_sort('seller'),
        'sort_price': get_toggle_sort('price'),
        'sort_lender': get_toggle_sort('lender'),
        'sort_rehab': get_toggle_sort('rehab_cost'),
        'sort_sell_title': get_toggle_sort('sell_title'),
        'sort_sale_price': get_toggle_sort('sale_price'),
        'sort_sell_date': get_toggle_sort('sell_date'),
        'sort_arv': get_toggle_sort('arv'),
    }
    return render(request, 'dashboard/index.html', context)


