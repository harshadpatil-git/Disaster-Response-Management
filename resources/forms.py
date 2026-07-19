from django import forms
from .models import ResourceInventory, ResourceDispatch
from incidents.models import Incident

class ResourceInventoryForm(forms.ModelForm):
    class Meta:
        model = ResourceInventory
        fields = ['resource_type', 'quantity', 'low_stock_threshold']
        widgets = {
            'resource_type': forms.Select(attrs={'class': 'form-select'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'low_stock_threshold': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
        }

class ResourceDispatchForm(forms.Form):
    inventory = forms.ModelChoiceField(
        queryset=ResourceInventory.objects.none(),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label="Select Resource from Stock"
    )
    incident = forms.ModelChoiceField(
        queryset=Incident.objects.exclude(status='resolved'),
        widget=forms.Select(attrs={'class': 'form-select'}),
        label="Target Active Incident"
    )
    quantity = forms.IntegerField(
        min_value=1,
        widget=forms.NumberInput(attrs={'class': 'form-control'}),
        label="Quantity to Dispatch"
    )
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Dispatch notes (e.g., driver details, route instructions)...'})
    )
    
    def __init__(self, *args, **kwargs):
        ngo_user = kwargs.pop('ngo_user', None)
        super().__init__(*args, **kwargs)
        if ngo_user:
            self.fields['inventory'].queryset = ResourceInventory.objects.filter(ngo=ngo_user)

    def clean(self):
        cleaned_data = super().clean()
        inventory = cleaned_data.get('inventory')
        quantity = cleaned_data.get('quantity')
        
        if inventory and quantity:
            if quantity > inventory.quantity:
                self.add_error('quantity', f"Insufficient stock! Available quantity: {inventory.quantity} units.")
        return cleaned_data
