from django import forms
from .models import Property

class PropertyForm(forms.ModelForm):
    class Meta:
        model = Property
        fields = [
            'llc_name', 'property_address', 'buy_date', 'buy_title',
            'seller', 'price', 'lender', 'rehab_cost', 'sell_title',
            'sale_price', 'sell_date', 'arv'
        ]
        widgets = {
            'llc_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter LLC Name'}),
            'property_address': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter Property Address', 'rows': 3}),
            'buy_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'buy_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Buy Title Status'}),
            'seller': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Seller Name'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'lender': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Lender Name'}),
            'rehab_cost': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'sell_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Sell Title Status'}),
            'sale_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'sell_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'arv': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
        }
