from django.shortcuts import render
from django.db.models import Sum
from users.models import User, Subject
from resources.models import Resource


def home(request):
    """Home page view"""
    # Get statistics
    total_resources = Resource.objects.filter(status='approved').count()
    total_users = User.objects.filter(is_active=True).count()
    total_subjects = Subject.objects.count()
    total_downloads = Resource.objects.filter(status='approved').aggregate(
        total=Sum('downloads')
    )['total'] or 0
    
    # Get featured resources (top rated)
    featured_resources = Resource.objects.filter(
        status='approved'
    ).order_by('-average_rating', '-views')[:6]
    
    # Get all subjects for search
    subjects = Subject.objects.all().order_by('name')
    
    context = {
        'total_resources': total_resources,
        'total_users': total_users,
        'total_subjects': total_subjects,
        'total_downloads': total_downloads,
        'featured_resources': featured_resources,
        'subjects': subjects,
    }
    
    return render(request, 'home.html', context)

