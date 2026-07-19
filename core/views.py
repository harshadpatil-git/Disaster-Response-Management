from django.shortcuts import render, redirect

def home(request):
    """
    Home landing page. Redirects authenticated users based on their profile role.
    """
    if request.user.is_authenticated:
        try:
            profile = request.user.profile
            if profile.role == 'control_room_admin':
                return redirect('dashboard:control_room')
            elif profile.role in ['volunteer', 'ngo_admin']:
                return redirect('volunteers:dashboard')
            else:
                return redirect('incidents:my_incidents')
        except AttributeError:
            # Fallback if profile doesn't exist
            return redirect('incidents:my_incidents')
    return render(request, 'home.html')
