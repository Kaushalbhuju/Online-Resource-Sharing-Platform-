from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Resource, Bookmark
from users.models import Subject, GradeLevel, Tag


def browse_resources(request):
    """Browse resources with search and filtering"""
    resources = Resource.objects.filter(status='approved').order_by('-upload_date')
    
    # Search
    search = request.GET.get('search')
    if search:
        resources = resources.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search) |
            Q(tags__name__icontains=search)
        ).distinct()
    
    # Filters
    subject_id = request.GET.get('subject')
    if subject_id:
        resources = resources.filter(subject_id=subject_id)
    
    grade_level_id = request.GET.get('grade_level')
    if grade_level_id:
        resources = resources.filter(grade_level_id=grade_level_id)
    
    resource_type = request.GET.get('type')
    if resource_type:
        resources = resources.filter(resource_type=resource_type)
    
    # Ordering
    ordering = request.GET.get('ordering', '-upload_date')
    if ordering in ['upload_date', '-upload_date', 'title', '-title', 'average_rating', '-average_rating', 'views', '-views']:
        resources = resources.order_by(ordering)
    
    # Pagination
    paginator = Paginator(resources, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get filter options
    subjects = Subject.objects.all().order_by('name')
    grade_levels = GradeLevel.objects.all().order_by('order')
    
    context = {
        'page_obj': page_obj,
        'subjects': subjects,
        'grade_levels': grade_levels,
        'search': search,
        'selected_subject': subject_id,
        'selected_grade_level': grade_level_id,
        'selected_type': resource_type,
        'ordering': ordering,
    }
    
    return render(request, 'resources/browse.html', context)


def resource_detail(request, resource_id):
    """Resource detail view"""
    resource = get_object_or_404(Resource, id=resource_id, status='approved')
    
    # Increment view count
    Resource.objects.filter(id=resource_id).update(views=resource.views + 1)
    
    # Check if bookmarked by current user
    is_bookmarked = False
    if request.user.is_authenticated:
        is_bookmarked = Bookmark.objects.filter(
            user=request.user, resource=resource
        ).exists()
    
    context = {
        'resource': resource,
        'is_bookmarked': is_bookmarked,
    }
    
    return render(request, 'resources/detail.html', context)


@login_required
def upload_resource(request):
    """Upload resource view"""
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        resource_type = request.POST.get('resource_type')
        subject_id = request.POST.get('subject')
        grade_level_id = request.POST.get('grade_level')
        file = request.FILES.get('file')
        url = request.POST.get('url')
        tag_ids = request.POST.getlist('tags')
        
        # Validation
        if not file and not url:
            messages.error(request, "Please provide either a file or URL.")
            return render(request, 'resources/upload.html', get_upload_context())
        
        if file and url:
            messages.error(request, "Please provide either a file or URL, not both.")
            return render(request, 'resources/upload.html', get_upload_context())
        
        try:
            # Create resource
            resource = Resource.objects.create(
                title=title,
                description=description,
                resource_type=resource_type,
                uploaded_by=request.user,
                subject_id=subject_id,
                grade_level_id=grade_level_id,
                file=file,
                url=url,
                status='pending'  # Requires approval
            )
            
            # Add tags
            if tag_ids:
                resource.tags.set(tag_ids)
            
            messages.success(request, "Resource uploaded successfully! It will be reviewed before being published.")
            return redirect('resources:my_resources')
            
        except Exception as e:
            messages.error(request, f"Error uploading resource: {str(e)}")
    
    return render(request, 'resources/upload.html', get_upload_context())


def get_upload_context():
    """Get context for upload form"""
    return {
        'subjects': Subject.objects.all().order_by('name'),
        'grade_levels': GradeLevel.objects.all().order_by('order'),
        'tags': Tag.objects.all().order_by('name'),
        'resource_types': Resource.RESOURCE_TYPE_CHOICES,
    }


@login_required
def my_resources(request):
    """User's uploaded resources"""
    resources = Resource.objects.filter(uploaded_by=request.user).order_by('-upload_date')
    
    # Pagination
    paginator = Paginator(resources, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    
    return render(request, 'resources/my_resources.html', context)


@login_required
def bookmarks(request):
    """User's bookmarked resources"""
    bookmarks = Bookmark.objects.filter(user=request.user).order_by('-timestamp')
    
    # Pagination
    paginator = Paginator(bookmarks, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    
    return render(request, 'resources/bookmarks.html', context)

