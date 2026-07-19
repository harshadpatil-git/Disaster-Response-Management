from django import forms
from django.contrib.auth.models import User
from .models import VolunteerProfile

class VolunteerProfileForm(forms.ModelForm):
    skills = forms.MultipleChoiceField(
        choices=VolunteerProfile.SKILL_CHOICES,
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
        required=True,
        help_text='Select your disaster response skills'
    )
    
    class Meta:
        model = VolunteerProfile
        fields = ['skills', 'organization', 'is_available']
        widgets = {
            'organization': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'NGO or Organization (e.g., Red Cross, NDRF)'}),
            'is_available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Populate initial value for MultipleChoiceField if model exists
        if self.instance and self.instance.pk:
            self.fields['skills'].initial = self.instance.skills

    def save(self, commit=True):
        instance = super().save(commit=False)
        # Convert skills list to JSON field list representation
        instance.skills = self.cleaned_data['skills']
        if commit:
            instance.save()
        return instance

class AssignVolunteerForm(forms.Form):
    volunteer = forms.ModelChoiceField(
        queryset=User.objects.filter(profile__role='volunteer', profile__is_verified=True),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label="Select Volunteer"
    )
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Optional assignment instructions...'})
    )
