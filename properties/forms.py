from django import forms
from .models import Property, PropertyDocument, PropertyUpdate, PropertyExpense, PropertyAssignment
from .sheet_config import SHEET_CONFIGS, normalize_sheet_key

class PropertyForm(forms.ModelForm):
    class Meta:
        model = Property
        fields = [
            'llc_name', 'property_address', 'stage_status', 'in_portfolio', 'status',
            'ready_for_rehab_status', 'rehab_status',
            'crew_name', 'rehab_type', 'buy_date', 'buy_title', 'seller',
            'price', 'lender', 'lender_part', 'buyer_part', 'lending',
            'rehab_cost', 'arv', 'sell_title', 'list_price', 'sale_price',
            'sell_date', 'notes'
        ]
        widgets = {
            'llc_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter LLC Name'}),
            'property_address': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter Property Address', 'rows': 3}),
            'stage_status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter stage (e.g. portfolio, rehab, etc.)'}),
            'in_portfolio': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter status'}),
            'ready_for_rehab_status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter ready for rehab status'}),
            'rehab_status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter rehab status'}),
            'crew_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Crew/Contractor Name'}),
            'rehab_type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Touchups, Full Rehab, ASIS'}),
            'buy_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d'),
            'buy_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Buy Title Status'}),
            'seller': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Seller Name'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'lender': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Lender Name'}),
            'lender_part': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'buyer_part': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'lending': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'rehab_cost': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'arv': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'sell_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Sell Title Status'}),
            'list_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'sale_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'sell_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d'),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Internal notes, special terms, etc.'}),
        }

    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price is not None and price < 0:
            raise forms.ValidationError("Price cannot be negative.")
        return price

    def clean_rehab_cost(self):
        cost = self.cleaned_data.get('rehab_cost')
        if cost is not None and cost < 0:
            raise forms.ValidationError("Rehab cost cannot be negative.")
        return cost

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
    'status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter status'}),
    'ready_for_rehab_status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter status'}),
    'rehab_status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter status'}),
    'stage_status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter stage'}),
    'buy_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d'),
    'buy_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter buy title status'}),
    'seller': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter seller name'}),
    'lender': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter lender name'}),
    'llc_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter LLC name'}),
    'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
    'lender_part': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
    'buyer_part': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
    'arv': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
    'rehab_type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter rehab type'}),
    'crew_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter crew name'}),
    'list_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
    'sale_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
    'sell_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d'),
    'rehab_cost': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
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
            'property_address', 'buy_date', 'buy_title', 'seller', 'lender',
            'llc_name', 'price', 'lender_part', 'buyer_part', 'arv'
        ]
        widgets = {k: STANDARD_WIDGETS[k] for k in fields}


class ReadyForRehabPropertyForm(BaseSheetPropertyForm):
    sheet_key = 'ready_for_rehab'
    ready_for_rehab_status = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter status'}),
        label='Status'
    )

    class Meta:
        model = Property
        fields = [
            'rehab_type', 'property_address', 'ready_for_rehab_status', 'buy_date', 'buy_title', 'seller',
            'lender', 'llc_name', 'price', 'sell_date', 'sale_price',
            'rehab_cost', 'arv'
        ]
        widgets = {k: STANDARD_WIDGETS[k] for k in fields if k != 'ready_for_rehab_status'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and not self.initial.get('ready_for_rehab_status'):
            val = getattr(self.instance, 'ready_for_rehab_status', None)
            if not val and getattr(self.instance, 'stage_status', None) == 'ready_for_rehab':
                val = getattr(self.instance, 'status', None)
            if val:
                self.initial['ready_for_rehab_status'] = val


class RehabPropertyForm(BaseSheetPropertyForm):
    sheet_key = 'rehab'
    rehab_status = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter status'}),
        label='Status'
    )

    class Meta:
        model = Property
        fields = [
            'crew_name', 'property_address', 'rehab_status', 'buy_date', 'buy_title', 'seller',
            'lender', 'llc_name', 'price', 'sell_date', 'sale_price',
            'rehab_cost', 'arv'
        ]
        widgets = {k: STANDARD_WIDGETS[k] for k in fields if k != 'rehab_status'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and not self.initial.get('rehab_status'):
            val = getattr(self.instance, 'rehab_status', None)
            if not val and getattr(self.instance, 'stage_status', None) == 'rehab':
                val = getattr(self.instance, 'status', None)
            if val:
                self.initial['rehab_status'] = val


class CloseToFinishPropertyForm(BaseSheetPropertyForm):
    sheet_key = 'close_to_finish'
    class Meta:
        model = Property
        fields = [
            'property_address', 'buy_date', 'buy_title', 'seller', 'lender',
            'llc_name', 'price', 'list_price', 'sell_date', 'rehab_cost', 'arv'
        ]
        widgets = {k: STANDARD_WIDGETS[k] for k in fields}


class ActivePropertyForm(BaseSheetPropertyForm):
    sheet_key = 'active'
    class Meta:
        model = Property
        fields = [
            'property_address', 'buy_date', 'buy_title', 'seller', 'lender',
            'llc_name', 'price', 'sale_price', 'sell_date', 'rehab_cost', 'arv'
        ]
        widgets = {k: STANDARD_WIDGETS[k] for k in fields}


class SalePendingPropertyForm(BaseSheetPropertyForm):
    sheet_key = 'sale_pending'
    class Meta:
        model = Property
        fields = [
            'property_address', 'buy_date', 'buy_title', 'seller', 'lender',
            'llc_name', 'price', 'sale_price', 'sell_date', 'rehab_cost', 'arv'
        ]
        widgets = {k: STANDARD_WIDGETS[k] for k in fields}


class SoldPropertyForm(BaseSheetPropertyForm):
    sheet_key = 'sold'
    class Meta:
        model = Property
        fields = [
            'property_address', 'buy_date', 'buy_title', 'seller', 'lender',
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
            'buyer_part', 'lender_part', 'sell_date', 'sale_price'
        ]
        widgets = {
            'property_address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Enter property address'}),
            'llc_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter LLC name'}),
            'buy_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d'),
            'buy_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter buy title'}),
            'sell_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter sell title'}),
            'seller': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter seller name'}),
            'lender': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter lender name'}),
            'status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter status'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'sale_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'sell_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}, format='%Y-%m-%d'),
            'x_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'arv': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter ARV'}),
            'lending': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'buyer_part': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'lender_part': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
        }


SHEET_FORM_MAP = {
    'portfolio': PortfolioPropertyForm,
    'buy_pending': BuyPendingPropertyForm,
    'ready_for_rehab': ReadyForRehabPropertyForm,
    'rehab': RehabPropertyForm,
    'close_to_finish': CloseToFinishPropertyForm,
    'active': ActivePropertyForm,
    'sale_pending': SalePendingPropertyForm,
    'sold': SoldPropertyForm,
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
