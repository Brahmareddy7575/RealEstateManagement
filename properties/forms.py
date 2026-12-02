from django import forms
from .models import Property, PropertyDocument, PropertyUpdate, PropertyExpense, PropertyAssignment
from .sheet_config import SHEET_CONFIGS, normalize_sheet_key

STATUS_CHOICES = [
    ('Buy Pending', 'Buy Pending'),
    ('ReadyToRehab', 'ReadyToRehab'),
    ('Rehab', 'Rehab'),
    ('Close to Finish', 'Close to Finish'),
    ('Active', 'Active'),
    ('Sale Pending', 'Sale Pending'),
    ('Sold', 'Sold'),
    # 19 Subcategory Status Values (stored directly in existing Status VARCHAR(50) column)
    ('Ready for Rehab_Decision Pending', 'Ready for Rehab Decision Pending'),
    ('Ready for Rehab_Seller Occupied', 'Ready for Rehab Seller Occupied'),
    ('Ready for Rehab_Touch-Ups Ready', 'Ready for Rehab Touch-Ups Ready'),
    ('Ready for Rehab_ASIS Ready', 'Ready for Rehab ASIS Ready'),
    ('Ready for Rehab_Full Rehab Ready', 'Ready for Rehab Full Rehab Ready'),
    ('Rehab_Full Rehab', 'Rehab Full Rehab'),
    ('Rehab_Touch-Ups', 'Rehab Touch-Ups'),
    ('Rehab_ASIS', 'Rehab ASIS'),
    ('Active_Full Rehab', 'Active Full Rehab'),
    ('Active_Touch-Ups', 'Active Touch-Ups'),
    ('Active_Move-In Ready Coming Soon', 'Active Move-In Ready Coming Soon'),
    ('Active_ASIS', 'Active ASIS'),
    ('Active_AS-IS Coming Soon', 'Active AS-IS Coming Soon'),
    ('Sold_Rehab', 'Sold Rehab'),
    ('Sold_Touch-Ups', 'Sold Touch-Ups'),
    ('Sold_ASIS', 'Sold ASIS'),
    ('Sale Pending_Rehab', 'Sale Pending Rehab'),
    ('Sale Pending_Touch-Ups', 'Sale Pending Touch-Ups'),
    ('Sale Pending_ASIS', 'Sale Pending ASIS'),
]

STATUS_DROPDOWN_CHOICES = [('', '-- Select Status --')] + STATUS_CHOICES

class PropertyForm(forms.ModelForm):
    class Meta:
        model = Property
        fields = [
            'llc_name', 'property_address', 'status',
            'buy_date', 'buy_title', 'seller',
            'price', 'lender', 'lender_part', 'buyer_part', 'lending',
            'arv', 'sell_title', 'sale_price', 'sell_date', 'x_price',
            'Crew', 'RehabBudget', 'SellerProceeds'
        ]
        widgets = {
            'llc_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter LLC Name'}),
            'property_address': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter Property Address', 'rows': 3}),
            'status': forms.Select(choices=STATUS_DROPDOWN_CHOICES, attrs={'class': 'form-select'}),
            'buy_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d'),
            'buy_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Buy Title Status'}),
            'seller': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Seller Name'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'lender': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Lender Name'}),
            'lender_part': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'buyer_part': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'lending': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'arv': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'sell_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Sell Title Status'}),
            'sale_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'sell_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d'),
            'x_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'Crew': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Crew'}),
            'RehabBudget': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'SellerProceeds': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'status' in self.fields:
            self.fields['status'].widget = forms.Select(
                choices=STATUS_DROPDOWN_CHOICES,
                attrs={'class': 'form-select'}
            )
            curr = getattr(self.instance, 'status', None) if self.instance else None
            initial_val = self.initial.get('status') if hasattr(self, 'initial') and self.initial else None
            effective_status = curr or initial_val
            if effective_status and effective_status not in [c[0] for c in STATUS_CHOICES]:
                self.fields['status'].choices = STATUS_DROPDOWN_CHOICES + [(effective_status, effective_status)]

    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price is not None and price < 0:
            raise forms.ValidationError("Price cannot be negative.")
        return price

    def clean_sale_price(self):
        sale_price = self.cleaned_data.get('sale_price')
        if sale_price is not None and sale_price < 0:
            raise forms.ValidationError("Sale price cannot be negative.")
        return sale_price

    def clean_arv(self):
        arv = self.cleaned_data.get('arv')
        if arv:
            try:
                num = float(str(arv).replace('$', '').replace(',', '').strip())
                if num < 0:
                    raise forms.ValidationError("ARV cannot be negative.")
            except forms.ValidationError:
                raise
            except (ValueError, TypeError):
                pass
        return arv

    def clean(self):
        cleaned_data = super().clean()
        buy_date = cleaned_data.get('buy_date')
        sell_date = cleaned_data.get('sell_date')
        if buy_date and sell_date and sell_date < buy_date:
            self.add_error('sell_date', "Sell date cannot be earlier than buy date.")
        return cleaned_data


# ==============================================================================
# Sheet-Specific Form Infrastructure
# ==============================================================================

STANDARD_WIDGETS = {
    'property_address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Enter property address'}),
    'status': forms.Select(choices=STATUS_DROPDOWN_CHOICES, attrs={'class': 'form-select'}),
    'ready_for_rehab_status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter status'}),
    'rehab_status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter status'}),
    'stage_status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter stage'}),
    'buy_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d'),
    'buy_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter buy title status'}),
    'sell_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter sell title status'}),
    'seller': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter seller name'}),
    'lender': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter lender name'}),
    'llc_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter LLC name'}),
    'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
    'lending': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
    'lender_part': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
    'buyer_part': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
    'arv': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
    'rehab_type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter rehab type'}),
    'crew_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter crew name'}),
    'list_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
    'sale_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
    'sell_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d'),
    'rehab_cost': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
    'Crew': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Crew'}),
    'RehabBudget': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
    'SellerProceeds': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
}

class BaseSheetPropertyForm(forms.ModelForm):
    sheet_key = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # All columns in sheet forms are optional/nullable as per Excel specs
        for field_name, field in self.fields.items():
            field.required = False
        
        # Apply exact Excel column labels from SHEET_CONFIGS
        if self.sheet_key and self.sheet_key in SHEET_CONFIGS:
            labels_map = SHEET_CONFIGS[self.sheet_key].get('field_labels', {})
            for field_name, label in labels_map.items():
                if field_name in self.fields:
                    self.fields[field_name].label = label

        # Apply select widget and choices for status dropdown
        if 'status' in self.fields:
            self.fields['status'].widget = forms.Select(
                choices=STATUS_DROPDOWN_CHOICES,
                attrs={'class': 'form-select'}
            )
            curr = getattr(self.instance, 'status', None) if self.instance else None
            initial_val = self.initial.get('status') if hasattr(self, 'initial') and self.initial else None
            effective_status = curr or initial_val
            if effective_status and effective_status not in [c[0] for c in STATUS_CHOICES]:
                self.fields['status'].choices = STATUS_DROPDOWN_CHOICES + [(effective_status, effective_status)]

    def clean_price(self):
        val = self.cleaned_data.get('price')
        if val is not None and val < 0:
            raise forms.ValidationError("Price cannot be negative.")
        return val

    def clean_lender_part(self):
        val = self.cleaned_data.get('lender_part')
        if val is not None and val < 0:
            raise forms.ValidationError("Lender Part cannot be negative.")
        return val

    def clean_buyer_part(self):
        val = self.cleaned_data.get('buyer_part')
        if val is not None and val < 0:
            raise forms.ValidationError("Buyer Part cannot be negative.")
        return val

    def clean_rehab_cost(self):
        val = self.cleaned_data.get('rehab_cost')
        if val is not None and val < 0:
            raise forms.ValidationError("Rehab Budget cannot be negative.")
        return val

    def clean_sale_price(self):
        val = self.cleaned_data.get('sale_price')
        if val is not None and val < 0:
            raise forms.ValidationError("Sale Price cannot be negative.")
        return val

    def clean_list_price(self):
        val = self.cleaned_data.get('list_price')
        if val is not None and val < 0:
            raise forms.ValidationError("List Price cannot be negative.")
        return val

    def clean_arv(self):
        val = self.cleaned_data.get('arv')
        if val:
            try:
                num = float(str(val).replace('$', '').replace(',', '').strip())
                if num < 0:
                    raise forms.ValidationError("ARV cannot be negative.")
            except forms.ValidationError:
                raise
            except (ValueError, TypeError):
                pass
        return val

    def clean(self):
        cleaned_data = super().clean()
        buy_date = cleaned_data.get('buy_date')
        sell_date = cleaned_data.get('sell_date')
        if buy_date and sell_date:
            b_val = buy_date.date() if hasattr(buy_date, 'hour') else buy_date
            s_val = sell_date.date() if hasattr(sell_date, 'hour') else sell_date
            if s_val < b_val:
                self.add_error('sell_date', "Sale/Sell date cannot be earlier than buy date.")
        return cleaned_data


class BuyPendingPropertyForm(BaseSheetPropertyForm):
    sheet_key = 'buy_pending'
    class Meta:
        model = Property
        fields = [
            'property_address', 'status', 'buy_date', 'buy_title', 'seller', 'lender',
            'llc_name', 'price', 'lender_part', 'buyer_part', 'arv'
        ]
        widgets = {k: STANDARD_WIDGETS[k] for k in fields}


class ReadyForRehabPropertyForm(BaseSheetPropertyForm):
    sheet_key = 'ready_for_rehab'

    class Meta:
        model = Property
        fields = [
            'property_address', 'status', 'buy_date', 'buy_title', 'seller',
            'lender', 'llc_name', 'price', 'sell_date', 'sale_price', 'arv'
        ]
        widgets = {k: STANDARD_WIDGETS[k] for k in fields if k in STANDARD_WIDGETS}


class RehabPropertyForm(BaseSheetPropertyForm):
    sheet_key = 'rehab'

    class Meta:
        model = Property
        fields = [
            'property_address', 'status', 'buy_date', 'buy_title', 'seller',
            'lender', 'llc_name', 'price', 'sell_date', 'sale_price', 'arv'
        ]
        widgets = {k: STANDARD_WIDGETS[k] for k in fields if k in STANDARD_WIDGETS}


class CloseToFinishPropertyForm(BaseSheetPropertyForm):
    sheet_key = 'close_to_finish'
    class Meta:
        model = Property
        fields = [
            'property_address', 'status', 'buy_date', 'buy_title', 'seller', 'lender',
            'llc_name', 'price', 'sell_date', 'arv'
        ]
        widgets = {k: STANDARD_WIDGETS[k] for k in fields if k in STANDARD_WIDGETS}


class ActivePropertyForm(BaseSheetPropertyForm):
    sheet_key = 'active'
    class Meta:
        model = Property
        fields = [
            'property_address', 'status', 'buy_date', 'buy_title', 'seller', 'lender',
            'llc_name', 'price', 'sale_price', 'sell_date', 'arv'
        ]
        widgets = {k: STANDARD_WIDGETS[k] for k in fields if k in STANDARD_WIDGETS}


class SalePendingPropertyForm(BaseSheetPropertyForm):
    sheet_key = 'sale_pending'
    class Meta:
        model = Property
        fields = [
            'property_address', 'status', 'buy_date', 'buy_title', 'seller', 'lender',
            'llc_name', 'price', 'sale_price', 'sell_date', 'arv'
        ]
        widgets = {k: STANDARD_WIDGETS[k] for k in fields if k in STANDARD_WIDGETS}


class SoldPropertyForm(BaseSheetPropertyForm):
    sheet_key = 'sold'
    class Meta:
        model = Property
        fields = [
            'property_address', 'status', 'buy_date', 'buy_title', 'seller', 'lender',
            'llc_name', 'price', 'sale_price', 'sell_date'
        ]
        widgets = {k: STANDARD_WIDGETS[k] for k in fields}


class PortfolioPropertyForm(BaseSheetPropertyForm):
    sheet_key = 'portfolio'

    class Meta:
        model = Property
        fields = [
            'property_address', 'llc_name', 'buy_date', 'buy_title', 'sell_title',
            'seller', 'lender', 'status', 'price', 'x_price', 'arv', 'lending',
            'buyer_part', 'lender_part', 'sell_date', 'sale_price',
            'Crew', 'RehabBudget', 'SellerProceeds'
        ]
        widgets = {
            'property_address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Enter property address'}),
            'llc_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter LLC name'}),
            'buy_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d'),
            'buy_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter buy title'}),
            'sell_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter sell title'}),
            'seller': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter seller name'}),
            'lender': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter lender name'}),
            'status': forms.Select(choices=STATUS_DROPDOWN_CHOICES, attrs={'class': 'form-select'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'sale_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'sell_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d'),
            'x_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'arv': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter ARV'}),
            'lending': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'buyer_part': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'lender_part': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'Crew': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Crew'}),
            'RehabBudget': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'SellerProceeds': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
        }


class AsisActivePropertyForm(BaseSheetPropertyForm):
    sheet_key = 'asis_active'
    class Meta:
        model = Property
        fields = [
            'llc_name', 'property_address', 'buy_date', 'buy_title', 'sell_title',
            'seller', 'lender', 'status', 'price', 'arv', 'lending',
            'buyer_part', 'lender_part', 'sale_price', 'sell_date'
        ]
        widgets = {k: STANDARD_WIDGETS[k] for k in fields}


class AsisPendingPropertyForm(BaseSheetPropertyForm):
    sheet_key = 'asis_pending'
    class Meta:
        model = Property
        fields = [
            'llc_name', 'property_address', 'buy_date', 'buy_title', 'sell_title',
            'seller', 'lender', 'status', 'price', 'arv', 'lending',
            'buyer_part', 'lender_part', 'sale_price', 'sell_date'
        ]
        widgets = {k: STANDARD_WIDGETS[k] for k in fields}


SHEET_FORM_MAP = {
    'portfolio': PortfolioPropertyForm,
    'buy_pending': BuyPendingPropertyForm,
    'ready_for_rehab': ReadyForRehabPropertyForm,
    'rehab': RehabPropertyForm,
    'close_to_finish': CloseToFinishPropertyForm,
    'active': ActivePropertyForm,
    'sale_pending': SalePendingPropertyForm,
    'sold': SoldPropertyForm,
    'asis_active': AsisActivePropertyForm,
    'asis_pending': AsisPendingPropertyForm,
}

def get_sheet_property_form_class(sheet_key):
    """Retrieve the sheet-specific ModelForm class for a given sheet key."""
    norm = normalize_sheet_key(sheet_key)
    return SHEET_FORM_MAP.get(norm, BuyPendingPropertyForm)


# ==============================================================================
# Related Model Forms
# ==============================================================================

class PropertyDocumentForm(forms.ModelForm):
    class Meta:
        model = PropertyDocument
        fields = ['property', 'document_name', 'document_type', 'file', 'notes']
        widgets = {
            'property': forms.Select(attrs={'class': 'form-select'}),
            'document_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Title Deed, Purchase Agreement'}),
            'document_type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Contract, Inspection, Closing, Insurance'}),
            'file': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Notes about this document'}),
        }


class PropertyUpdateForm(forms.ModelForm):
    class Meta:
        model = PropertyUpdate
        fields = ['property', 'update_type', 'notes']
        widgets = {
            'property': forms.Select(attrs={'class': 'form-select'}),
            'update_type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Inspection, Milestone, Touchup'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Update details'}),
        }


class PropertyExpenseForm(forms.ModelForm):
    class Meta:
        model = PropertyExpense
        fields = ['property', 'expense_type', 'amount', 'expense_date', 'payee', 'notes']
        widgets = {
            'property': forms.Select(attrs={'class': 'form-select'}),
            'expense_type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Rehab, Permits, Legal, Utility'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'expense_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d'),
            'payee': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Payee or Contractor name'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Expense description'}),
        }


class PropertyAssignmentForm(forms.ModelForm):
    class Meta:
        model = PropertyAssignment
        fields = ['property', 'assigned_user', 'crew_name', 'role', 'assigned_date', 'notes']
        widgets = {
            'property': forms.Select(attrs={'class': 'form-select'}),
            'assigned_user': forms.Select(attrs={'class': 'form-select'}),
            'crew_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Contractor or Crew Name'}),
            'role': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Lead Contractor, Electrician, Painter'}),
            'assigned_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d'),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Assignment notes'}),
        }
