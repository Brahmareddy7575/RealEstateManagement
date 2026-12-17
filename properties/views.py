import os
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import Http404, HttpResponseForbidden
from django.views.decorators.http import require_POST
from accounts.decorators import admin_required
from .models import Property, PropertyUpdate, PropertyExpense, PropertyAssignment
from .forms import (
    PropertyForm,
    PropertyUpdateForm,
    PropertyExpenseForm,
    PropertyAssignmentForm,
    STATUS_CHOICES,
    get_sheet_property_form_class,
)
from .sheet_config import get_valid_sheet_key, get_sheet_config, SHEET_CONFIGS, SUBCATEGORY_MAP


# Mapping from sheet key to default database Status value
SHEET_DEFAULT_STATUS = {
    'buy_pending': 'Buy Pending',
    'ready_for_rehab': 'ReadyToRehab',
    'rehab': 'Rehab',
    'close_to_finish': 'CloseToFinish',
    'active': 'Active',
    'sale_pending': 'Sale Pending',
    'sold': 'Sold',
    'asis_active': 'ASIS Active',
    'asis_pending': 'ASIS Pending',
}


# ==============================================================================
# Sheet-Specific CRUD Views (7 Sheets)
# ==============================================================================

@login_required
@admin_required
def sheet_property_add_view(request, sheet):
    """
    Open an Add form containing only the fields belonging to the selected Excel sheet.
    Automatically assigns the property's Status to match the sheet so that the data
    is saved and visible in BOTH the respected sheet table and the Portfolio table.
    """
    norm_sheet = get_valid_sheet_key(sheet)
    if not norm_sheet:
        raise Http404("Sheet not found")
    config = get_sheet_config(norm_sheet)
    FormClass = get_sheet_property_form_class(norm_sheet)
    raw_sub = (request.GET.get('subcategory') or request.POST.get('subcategory') or '').strip()
    sub_config = SUBCATEGORY_MAP.get(raw_sub)
    valid_dropdown_statuses = {c[0] for c in STATUS_CHOICES}
    sheet_default = SHEET_DEFAULT_STATUS.get(norm_sheet)
    default_status = sub_config['status_values'][0] if sub_config else (sheet_default if sheet_default in valid_dropdown_statuses else None)

    if request.method == 'POST':
        form = FormClass(request.POST)
        if form.is_valid():
            property_obj = form.save(commit=False)
            if not property_obj.status and default_status:
                property_obj.status = default_status
            property_obj.save()
            if sub_config:
                success_msg = f"Property #{property_obj.PropertyID} created successfully in '{sub_config['name']}' and Portfolio."
            elif norm_sheet == 'portfolio':
                success_msg = f"Property #{property_obj.PropertyID} created successfully in 'Portfolio'."
            else:
                success_msg = f"Property #{property_obj.PropertyID} created successfully in '{config['name']}' and Portfolio."
            messages.success(request, success_msg)
            if sub_config:
                return redirect(f"{reverse('dashboard')}?sheet={norm_sheet}&subcategory={raw_sub}")
            return redirect(f"{reverse('dashboard')}?sheet={norm_sheet}")
    else:
        initial = {'status': default_status} if default_status else {}
        form = FormClass(initial=initial)

    context = {
        'form': form,
        'sheet': norm_sheet,
        'current_subcategory': raw_sub if sub_config else None,
        'sheet_name': sub_config['full_name'] if sub_config else config['name'],
        'sheet_config': config,
        'action': 'Add',
        'cancel_url': f"{reverse('dashboard')}?sheet={norm_sheet}&subcategory={raw_sub}" if sub_config else f"{reverse('dashboard')}?sheet={norm_sheet}",
    }
    return render(request, 'properties/sheet_form.html', context)


@login_required
@admin_required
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
    raw_sub = (request.GET.get('subcategory') or request.POST.get('subcategory') or '').strip()
    sub_config = SUBCATEGORY_MAP.get(raw_sub)
    valid_dropdown_statuses = {c[0] for c in STATUS_CHOICES}
    sheet_default = SHEET_DEFAULT_STATUS.get(norm_sheet)
    default_status = sub_config['status_values'][0] if sub_config else (sheet_default if sheet_default in valid_dropdown_statuses else None)

    if getattr(property_obj, 'is_deleted', False) and request.method == 'POST':
        messages.warning(request, "This property is soft-deleted. Please restore it before modifying.")
        if sub_config:
            return redirect(f"{reverse('dashboard')}?sheet={norm_sheet}&subcategory={raw_sub}")
        return redirect(f"{reverse('dashboard')}?sheet={norm_sheet}")

    if request.method == 'POST':
        form = FormClass(request.POST, instance=property_obj)
        if form.is_valid():
            updated_prop = form.save(commit=False)
            if default_status and not updated_prop.status and norm_sheet != 'portfolio':
                updated_prop.status = default_status
            updated_prop.save()
            messages.success(request, f"Property #{updated_prop.PropertyID} ({config['name']}) updated successfully.")
            if sub_config:
                # Redirect to the matching new subcategory if Status moved, otherwise stay in current subcategory
                new_status = (updated_prop.status or '').strip().lower()
                for s_key, s_cfg in SUBCATEGORY_MAP.items():
                    if any(v.lower() == new_status for v in s_cfg['status_values']):
                        return redirect(f"{reverse('dashboard')}?sheet={s_cfg['sheet_key']}&subcategory={s_key}")
                return redirect(f"{reverse('dashboard')}?sheet={norm_sheet}&subcategory={raw_sub}")
            return redirect(f"{reverse('dashboard')}?sheet={norm_sheet}")
    else:
        form = FormClass(instance=property_obj)

    context = {
        'form': form,
        'sheet': norm_sheet,
        'current_subcategory': raw_sub if sub_config else None,
        'sheet_name': sub_config['full_name'] if sub_config else config['name'],
        'sheet_config': config,
        'property_obj': property_obj,
        'action': 'Change',
        'cancel_url': f"{reverse('dashboard')}?sheet={norm_sheet}&subcategory={raw_sub}" if sub_config else f"{reverse('dashboard')}?sheet={norm_sheet}",
    }
    return render(request, 'properties/sheet_form.html', context)


@login_required
@admin_required
@require_POST
def sheet_property_delete_view(request, sheet, pk):
    """
    Hard-delete the property record from the database and cascade to related child records.
    """
    norm_sheet = get_valid_sheet_key(sheet)
    if not norm_sheet:
        raise Http404("Sheet not found")
    raw_sub = (request.GET.get('subcategory') or request.POST.get('subcategory') or '').strip()
    sub_config = SUBCATEGORY_MAP.get(raw_sub)
    property_obj = get_object_or_404(Property, pk=pk)
    prop_id = property_obj.PropertyID
    try:
        property_obj.delete()
        messages.success(request, f"Property #{prop_id} was successfully deleted from the database.")
    except Exception as e:
        messages.error(request, f"Failed to delete Property #{prop_id}: {e}")
    if sub_config:
        return redirect(f"{reverse('dashboard')}?sheet={norm_sheet}&subcategory={raw_sub}")
    return redirect(f"{reverse('dashboard')}?sheet={norm_sheet}")


# ==============================================================================
# Generic Property Views
# ==============================================================================

@login_required
@admin_required
def property_add_view(request):
    """
    Open the full Property add form using existing Property model fields.
    """
    if request.method == 'POST':
        form = PropertyForm(request.POST)
        if form.is_valid():
            property_obj = form.save()
            messages.success(request, f"Property #{property_obj.PropertyID} created successfully in 'Portfolio'.")
            return redirect('dashboard')
    else:
        stage = request.GET.get('stage')
        initial_status = request.GET.get('status') or (SHEET_DEFAULT_STATUS.get(stage, stage) if stage else '')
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

    if not getattr(request.user, 'is_admin_role', False) and (edit_mode or request.method == 'POST'):
        return HttpResponseForbidden("You do not have permission to modify properties.")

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
@admin_required
def property_edit_view(request, pk):
    return redirect(f"{reverse('property_detail', kwargs={'pk': pk})}?edit=true")


@login_required
@admin_required
@require_POST
def property_delete_view(request, pk):
    """
    Handle generic property deletion request (hard-delete from database).
    """
    property_obj = get_object_or_404(Property, pk=pk)
    prop_id = property_obj.PropertyID
    try:
        property_obj.delete()
        messages.success(request, f"Property #{prop_id} was successfully deleted from the database.")
    except Exception as e:
        messages.error(request, f"Failed to delete Property #{prop_id}: {e}")
    return redirect('dashboard')


@login_required
@admin_required
@require_POST
def property_restore_view(request, pk):
    """
    Handle generic property restore request.
    """
    property_obj = get_object_or_404(Property, pk=pk)
    if hasattr(Property, 'is_deleted'):
        try:
            property_obj.is_deleted = False
            property_obj.save(update_fields=['is_deleted'])
            messages.success(request, f"Property #{property_obj.PropertyID} restored successfully.")
        except Exception as e:
            messages.error(request, f"Failed to restore Property #{property_obj.PropertyID}: {e}")
    else:
        messages.info(request, f"Property #{property_obj.PropertyID} is active.")
    return redirect('dashboard')
