from django import forms

class BroadcastAlertForm(forms.Form):
    message = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Write alert message details (e.g. Flood warnings, Evacuation alerts, Safe routes directions)...'}),
        label="Alert Broadcast Message"
    )
    center_latitude = forms.FloatField(widget=forms.HiddenInput(attrs={'id': 'id_center_latitude'}))
    center_longitude = forms.FloatField(widget=forms.HiddenInput(attrs={'id': 'id_center_longitude'}))
    radius_km = forms.FloatField(
        initial=10.0,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5', 'min': '1.0'}),
        label="Radius Coverage (km)"
    )
