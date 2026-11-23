import os
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import Http404
from django.views.decorators.http import require_POST
from .models import Property, PropertyUpdate, PropertyExpense, PropertyAssignment
from .forms import (
    PropertyForm,
    PropertyUpdateForm,
    PropertyExpenseForm,
    PropertyAssignmentForm,
    get_sheet_property_form_class,
)
from .sheet_config import get_valid_sheet_key, get_sheet_config, SHEET_CONFIGS


# ==============================================================================
# Sheet-Specific CRUD Views (7 Sheets)
# ==============================================================================

@login_required
def sheet_property_add_view(request, sheet):
    """
    Open an Add form containing only the fields belonging to the selected Excel sheet.
    Uses existing Property model fields.
    """
    norm_sheet = get_valid_sheet_key(sheet)
    if not norm_sheet:
        raise Http404("Sheet not found")
    config = get_sheet_config(norm_sheet)
    FormClass = get_sheet_property_form_class(norm_sheet)

    if request.method == 'POST':
        form = FormClass(request.POST)
        if form.is_valid():
            property_obj = form.save()
            messages.success(request, f"Property #{property_obj.PropertyID} created successfully in '{config['name']}'.")
            return redirect(f"{reverse('dashboard')}?sheet={norm_sheet}")
    else:
        form = FormClass()

    context = {
        'form': form,
        'sheet': norm_sheet,
        'sheet_name': config['name'],
        'sheet_config': config,
        'action': 'Add',
        'cancel_url': f"{reverse('dashboard')}?sheet={norm_sheet}",
    }
    return render(request, 'properties/sheet_form.html', context)


@login_required
def sheet_property_change_view(request, sheet, pk):
    """
    Open a Change form allowing editing only the fields belonging to the selected Excel sheet.
    PropertyID is displayed as a read-only primary key.
    """
    norm_sheet = get_valid_sheet_key(sheet)
    if not norm_sheet:
        raise Http404("Sheet not found")
    config = get_sheet_config(norm_sheet)
    property_obj = get_object_or_404(Property, pk=pk)
    FormClass = get_sheet_property_form_class(norm_sheet)

    if getattr(property_obj, 'is_deleted', False) and request.method == 'POST':
        messages.warning(request, "This property is soft-deleted. Please restore it before modifying.")
        return redirect(f"{reverse('dashboard')}?sheet={norm_sheet}")

    if request.method == 'POST':
        form = FormClass(request.POST, instance=property_obj)
        if form.is_valid():
            updated_prop = form.save()
            messages.success(request, f"Property #{updated_prop.PropertyID} ({config['name']}) updated successfully.")
            return redirect(f"{reverse('dashboard')}?sheet={norm_sheet}")
    else:
        form = FormClass(instance=property_obj)

    context = {
        'form': form,
        'sheet': norm_sheet,
        'sheet_name': config['name'],
        'sheet_config': config,
        'property_obj': property_obj,
        'action': 'Change',
        'cancel_url': f"{reverse('dashboard')}?sheet={norm_sheet}",
    }
    return render(request, 'properties/sheet_form.html', context)


@login_required
@require_POST
def sheet_property_delete_view(request, sheet, pk):
    """
    Soft-delete the property record from the sheet view and redirect back to the sheet.
    """
    norm_sheet = get_valid_sheet_key(sheet)
    if not norm_sheet:
        raise Http404("Sheet not found")
    property_obj = get_object_or_404(Property, pk=pk)
    try:
        property_obj.is_deleted = True
        property_obj.save(update_fields=['is_deleted'])
        messages.success(request, f"Property #{property_obj.PropertyID} was successfully deleted.")
    except Exception as e:
        messages.error(request, f"Failed to delete Property #{property_obj.PropertyID}: {e}")
    return redirect(f"{reverse('dashboard')}?sheet={norm_sheet}")


# ==============================================================================
# Generic Property Views
# ==============================================================================

@login_required
def property_add_view(request):
    """
    Open the full Property add form using existing Property model fields.
    """
    if request.method == 'POST':
        form = PropertyForm(request.POST)
        if form.is_valid():
            property_obj = form.save()
            messages.success(request, f"Property #{property_obj.PropertyID} created successfully.")
            return redirect('dashboard')
    else:
        initial_status = request.GET.get('status') or request.GET.get('stage')
        initial = {'status': initial_status} if initial_status else {}
        form = PropertyForm(initial=initial)
    return render(request, 'properties/form.html', {'form': form, 'is_edit': False})


@login_required
def property_detail_view(request, pk):
    """
    View property details and associated records.
    """
    property_obj = get_object_or_404(Property, pk=pk)
    edit_mode = request.GET.get('edit', 'false') == 'true'

    if getattr(property_obj, 'is_deleted', False) and (edit_mode or request.method == 'POST'):
        messages.warning(request, "This property is soft-deleted. Please restore it before modifying.")
        return redirect('property_detail', pk=pk)
    
    if request.method == 'POST':
        form = PropertyForm(request.POST, instance=property_obj)
        if form.is_valid():
            updated_prop = form.save()
            messages.success(request, f"Property #{updated_prop.PropertyID} updated successfully.")
            return redirect('property_detail', pk=pk)
        else:
            edit_mode = True  # Keep in edit mode to show validation errors
    else:
        form = PropertyForm(instance=property_obj)

    # Associated records
    updates = property_obj.updates.all()
    expenses = property_obj.expenses.all()
    assignments = property_obj.assignments.all()

    # Pre-bound forms for inline creation
    update_form = PropertyUpdateForm(initial={'property': property_obj})
    expense_form = PropertyExpenseForm(initial={'property': property_obj})
    assignment_form = PropertyAssignmentForm(initial={'property': property_obj})
        
    return render(request, 'properties/detail.html', {
        'property': property_obj,
        'form': form,
        'edit_mode': edit_mode,
        'updates': updates,
        'expenses': expenses,
        'assignments': assignments,
        'update_form': update_form,
        'expense_form': expense_form,
        'assignment_form': assignment_form,
    })


@login_required
def property_edit_view(request, pk):
    return redirect(f"{reverse('property_detail', kwargs={'pk': pk})}?edit=true")


@login_required
@require_POST
def property_delete_view(request, pk):
    """
    Handle generic property deletion request (soft-delete).
    """
    property_obj = get_object_or_404(Property, pk=pk)
    try:
        property_obj.is_deleted = True
        property_obj.save(update_fields=['is_deleted'])
        messages.success(request, f"Property #{property_obj.PropertyID} was successfully deleted.")
    except Exception as e:
        messages.error(request, f"Failed to delete Property #{property_obj.PropertyID}: {e}")
    return redirect('dashboard')


@login_required
@require_POST
def property_restore_view(request, pk):
    """
    Handle generic property restore request.
    """
    property_obj = get_object_or_404(Property, pk=pk)
    try:
        property_obj.is_deleted = False
        property_obj.save(update_fields=['is_deleted'])
        messages.success(request, f"Property #{property_obj.PropertyID} restored successfully.")
    except Exception as e:
        messages.error(request, f"Failed to restore Property #{property_obj.PropertyID}: {e}")
    return redirect('dashboard')
