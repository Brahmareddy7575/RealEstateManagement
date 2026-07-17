from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Property
from .forms import PropertyForm

@login_required
def property_add_view(request):
    if request.method == 'POST':
        form = PropertyForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = PropertyForm()
    return render(request, 'properties/form.html', {'form': form, 'is_edit': False})

@login_required
def property_detail_view(request, pk):
    property_obj = get_object_or_404(Property, pk=pk)
    edit_mode = request.GET.get('edit', 'false') == 'true'
    
    if request.method == 'POST':
        form = PropertyForm(request.POST, instance=property_obj)
        if form.is_valid():
            form.save()
            return redirect('property_detail', pk=pk)
        else:
            edit_mode = True # Keep in edit mode to show errors
    else:
        form = PropertyForm(instance=property_obj)
        
    return render(request, 'properties/detail.html', {
        'property': property_obj,
        'form': form,
        'edit_mode': edit_mode
    })

@login_required
def property_edit_view(request, pk):
    # Redirect to property_detail with edit=true query parameter for unified UI
    return redirect(f"{redirect('property_detail', pk=pk).url}?edit=true")


@login_required
def property_delete_view(request, pk):
    if request.method == 'POST':
        property_obj = get_object_or_404(Property, pk=pk)
        property_obj.delete()
    return redirect('dashboard')



