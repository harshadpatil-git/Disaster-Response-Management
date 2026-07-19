from django import forms
from .models import Incident

class IncidentReportForm(forms.ModelForm):
    class Meta:
        model = Incident
        fields = ['category', 'description', 'people_affected', 'latitude', 'longitude', 'address', 'photo']
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe the emergency situation (what happened, current dangers, hazards)...'}),
            'people_affected': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'latitude': forms.HiddenInput(attrs={'id': 'id_latitude'}),
            'longitude': forms.HiddenInput(attrs={'id': 'id_longitude'}),
            'address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Approximate street address, locality or nearest landmark'}),
            'photo': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }

class IncidentStatusUpdateForm(forms.Form):
    status = forms.ChoiceField(
        choices=Incident.STATUS_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Add update notes (e.g., resources deployed, current observations, resolution steps)...'})
    )
