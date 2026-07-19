from django.shortcuts import render, get_object_or_404
from .models import SafetyCategory

def guide_list(request):
    """
    Public directory of safety categories.
    """
    categories = SafetyCategory.objects.all()
    return render(request, 'safety_guide/list.html', {'categories': categories})

def guide_detail(request, slug):
    """
    Dos and Don'ts checklist list for a specific disaster.
    """
    category = get_object_or_404(SafetyCategory, slug=slug)
    dos = category.tips.filter(is_do=True)
    donts = category.tips.filter(is_do=False)
    
    return render(request, 'safety_guide/detail.html', {
        'category': category,
        'dos': dos,
        'donts': donts
    })
