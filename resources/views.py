from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.urls import reverse

from .models import ResourceInventory, ResourceDispatch
from .forms import ResourceInventoryForm, ResourceDispatchForm
from incidents.models import Incident, IncidentTimeline
from accounts.decorators import role_required
from notifications.services import get_notification_service

@role_required('ngo_admin')
def inventory_list(request):
    """
    List resources of the logged-in NGO, flag low-stock entries, and allow additions.
    """
    inventories = ResourceInventory.objects.filter(ngo=request.user)
    
    if request.method == 'POST':
        form = ResourceInventoryForm(request.POST)
        if form.is_valid():
            inventory = form.save(commit=False)
            inventory.ngo = request.user
            
            # If item already exists, merge quantities
            existing = ResourceInventory.objects.filter(ngo=request.user, resource_type=inventory.resource_type).first()
            if existing:
                existing.quantity += inventory.quantity
                existing.low_stock_threshold = inventory.low_stock_threshold
                existing.save()
                messages.success(request, f"Merged stock quantity for {existing.get_resource_type_display()}.")
            else:
                inventory.save()
                messages.success(request, f"Added {inventory.get_resource_type_display()} to inventory.")
                
            return redirect('resources:inventory')
    else:
        form = ResourceInventoryForm()
        
    return render(request, 'resources/inventory.html', {
        'inventories': inventories,
        'form': form
    })

@role_required('ngo_admin')
def update_stock(request, pk):
    """
    Inline stock count updater.
    """
    inventory = get_object_or_404(ResourceInventory, pk=pk, ngo=request.user)
    if request.method == 'POST':
        qty = request.POST.get('quantity')
        try:
            qty = int(qty)
            if qty < 0:
                raise ValueError("Quantity cannot be negative")
            inventory.quantity = qty
            inventory.save()
            messages.success(request, f"Updated {inventory.get_resource_type_display()} stock to {qty}.")
        except (ValueError, TypeError) as e:
            messages.error(request, f"Invalid quantity: {str(e)}")
            
    return redirect('resources:inventory')

@role_required('ngo_admin')
def dispatch_resource(request):
    """
    Dispatch resources to a specific active incident. Decrements inventory quantity.
    """
    if request.method == 'POST':
        form = ResourceDispatchForm(request.POST, ngo_user=request.user)
        if form.is_valid():
            inventory = form.cleaned_data['inventory']
            incident = form.cleaned_data['incident']
            qty = form.cleaned_data['quantity']
            notes = form.cleaned_data['notes']
            
            # Decrement stock
            inventory.quantity -= qty
            inventory.save()
            
            # Create dispatch record
            dispatch = ResourceDispatch.objects.create(
                inventory=inventory,
                incident=incident,
                quantity_dispatched=qty,
                dispatched_by=request.user,
                notes=notes
            )
            
            # Log on incident timeline
            IncidentTimeline.objects.create(
                incident=incident,
                actor=request.user,
                action='Resources Dispatched',
                details=f"NGO {request.user.username} dispatched {qty} units of {inventory.get_resource_type_display()}. Notes: {notes}",
            )
            
            # Check low stock threshold alert trigger
            if inventory.is_low_stock:
                notification_service = get_notification_service()
                notification_service.send_in_app(
                    user=request.user,
                    title="Low Stock Alert",
                    message=f"Your resource {inventory.get_resource_type_display()} is below the danger threshold! Stock remaining: {inventory.quantity} units.",
                    link=reverse('resources:inventory')
                )
                
            # Notify reporter that aid is en route
            notification_service = get_notification_service()
            notification_service.send(
                recipient=incident.reported_by,
                subject="Aid Dispatched",
                message=f"NGO aid is en route: {qty} units of {inventory.get_resource_type_display()} has been dispatched to your location.",
                channel='console'
            )
            
            messages.success(request, f"Successfully dispatched {qty} units of {inventory.get_resource_type_display()}.")
            return redirect('resources:inventory')
    else:
        form = ResourceDispatchForm(ngo_user=request.user)
        
    return render(request, 'resources/dispatch.html', {'form': form})

@role_required('ngo_admin')
def dispatch_history(request):
    """
    History log of all dispatches conducted by this NGO.
    """
    dispatches = ResourceDispatch.objects.filter(inventory__ngo=request.user).select_related('incident', 'inventory')
    return render(request, 'resources/history.html', {'dispatches': dispatches})
