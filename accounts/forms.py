from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Profile

class UserRegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=30, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(max_length=30, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control'}))
    phone = forms.CharField(max_length=15, required=True, widget=forms.TextInput(attrs={'class': 'form-control'}))
    role = forms.ChoiceField(
        choices=[('citizen', 'Citizen'), ('volunteer', 'Volunteer'), ('ngo_admin', 'NGO Admin')],
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    class Meta(UserCreationForm.Meta):
        fields = UserCreationForm.Meta.fields + ('first_name', 'last_name', 'email')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
            profile = user.profile
            profile.role = self.cleaned_data['role']
            profile.phone = self.cleaned_data['phone']
            # Default unverified for volunteer and NGO admins to require admin verify
            if profile.role in ['volunteer', 'ngo_admin']:
                profile.is_verified = False
            else:
                profile.is_verified = True
            profile.save()
        return user

class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['phone', 'home_latitude', 'home_longitude', 'alert_radius_km', 'sms_opt_in']
        widgets = {
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'home_latitude': forms.HiddenInput(attrs={'id': 'id_home_latitude'}),
            'home_longitude': forms.HiddenInput(attrs={'id': 'id_home_longitude'}),
            'alert_radius_km': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'sms_opt_in': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
