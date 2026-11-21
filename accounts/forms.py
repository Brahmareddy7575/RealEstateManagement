from django import forms
from .models import User

class UserCreationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'}), min_length=6)
    is_admin = forms.BooleanField(required=False, label="Is Admin (Grant Admin access)")
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'}),
        }
        
    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        is_admin = self.cleaned_data.get('is_admin', False)
        user.is_superuser = is_admin
        user.is_staff = is_admin
        if commit:
            user.save()
        return user

class UserEditForm(forms.ModelForm):
    is_admin = forms.BooleanField(required=False, label="Is Admin (Grant Admin access)")
    
    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name']
        widgets = {
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
        }
        
    def __init__(self, *args, current_user=None, **kwargs):
        self.current_user = current_user
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['is_admin'].initial = self.instance.is_superuser

    def clean_is_admin(self):
        # When an admin edits their own account, the is_admin field is disabled in HTML (not submitted)
        # Preserve their superuser status so they don't accidentally demote themselves
        if self.current_user and self.instance and self.instance.pk == self.current_user.pk:
            return self.instance.is_superuser
        # Otherwise read checkbox state: unchecked in HTML means not submitted / False
        return bool(self.cleaned_data.get('is_admin', False))

    def save(self, commit=True):
        user = super().save(commit=False)
        is_admin = self.cleaned_data.get('is_admin', False)
        user.is_superuser = is_admin
        user.is_staff = is_admin
        if commit:
            user.save()
        return user
