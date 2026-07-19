from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib import messages
from django.urls import reverse_lazy
from django.http import HttpResponseRedirect
from .forms import UserRegistrationForm, UserUpdateForm, ProfileUpdateForm
from .decorators import role_required

def register_view(request):
    if request.user.is_authenticated:
        return redirect('core:home')
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            role = user.profile.role
            login(request, user)
            
            if role in ['volunteer', 'ngo_admin']:
                messages.success(request, f"Registration successful! Your account as {role.upper()} is pending admin verification.")
            else:
                messages.success(request, "Registration successful!")
            return redirect('core:home')
    else:
        form = UserRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})

class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True
    
    def get_success_url(self):
        return reverse_lazy('core:home')

@login_required
def profile_view(request):
    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, instance=request.user.profile)
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, "Your profile has been updated successfully!")
            return redirect('accounts:profile')
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=request.user.profile)
    
    context = {
        'u_form': u_form,
        'p_form': p_form,
    }
    return render(request, 'accounts/profile.html', context)

@role_required('control_room_admin')
def user_list_view(request):
    role_filter = request.GET.get('role', '')
    users = User.objects.select_related('profile').all()
    if role_filter:
        users = users.filter(profile__role=role_filter)
        
    return render(request, 'accounts/user_list.html', {'users_list': users, 'role_filter': role_filter})

@role_required('control_room_admin')
def verify_user_view(request, user_id):
    user = get_object_or_404(User, pk=user_id)
    profile = user.profile
    profile.is_verified = not profile.is_verified
    profile.save()
    messages.success(request, f"User {user.username} verification status updated to {profile.is_verified}.")
    return HttpResponseRedirect(request.META.get('HTTP_REFERER', reverse_lazy('accounts:user_list')))
