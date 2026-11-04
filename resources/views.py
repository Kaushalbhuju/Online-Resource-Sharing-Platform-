from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Q, F
from .models import Resource, Rating, Review, Bookmark, Progress
from .serializers import (
    ResourceSerializer, ResourceCreateSerializer, ResourceUpdateSerializer,
    RatingSerializer, ReviewSerializer, BookmarkSerializer, ProgressSerializer
)
from algorithms.models import UserInteraction


class ResourceListCreateView(generics.ListCreateAPIView):
    """List all resources or create a new resource"""
    queryset = Resource.objects.filter(status='approved')
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ResourceCreateSerializer
        return ResourceSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter parameters
        search = self.request.query_params.get('search', None)
        subject_id = self.request.query_params.get('subject', None)
        grade_level_id = self.request.query_params.get('grade_level', None)
        resource_type = self.request.query_params.get('type', None)
        uploaded_by = self.request.query_params.get('uploaded_by', None)
        tags = self.request.query_params.getlist('tags', None)
        
        # Search functionality
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) |
                Q(description__icontains=search) |
                Q(tags__name__icontains=search)
            ).distinct()
        
        # Filter by subject
        if subject_id:
            queryset = queryset.filter(subject_id=subject_id)
        
        # Filter by grade level
        if grade_level_id:
            queryset = queryset.filter(grade_level_id=grade_level_id)
        
        # Filter by resource type
        if resource_type:
            queryset = queryset.filter(resource_type=resource_type)
        
        # Filter by uploader
        if uploaded_by:
            queryset = queryset.filter(uploaded_by_id=uploaded_by)
        
        # Filter by tags
        if tags:
            for tag in tags:
                queryset = queryset.filter(tags__name__icontains=tag)
        
        # Ordering
        ordering = self.request.query_params.get('ordering', '-upload_date')
        if ordering in ['upload_date', '-upload_date', 'title', '-title', 'average_rating', '-average_rating', 'views', '-views']:
            queryset = queryset.order_by(ordering)
        
        return queryset.distinct()


class ResourceDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete a resource"""
    queryset = Resource.objects.all()
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return ResourceUpdateSerializer
        return ResourceSerializer
    
    def get_object(self):
        obj = super().get_object()
        
        # Increment view count for GET requests
        if self.request.method == 'GET':
            Resource.objects.filter(id=obj.id).update(views=F('views') + 1)
            
            # Track user interaction
            if self.request.user.is_authenticated:
                UserInteraction.objects.create(
                    user=self.request.user,
                    resource=obj,
                    interaction_type='view'
                )
        
        return obj
    
    def perform_update(self, serializer):
        # Only allow the uploader to update
        if self.get_object().uploaded_by != self.request.user:
            raise permissions.PermissionDenied("You can only edit your own resources.")
        serializer.save()
    
    def perform_destroy(self, instance):
        # Only allow the uploader to delete
        if instance.uploaded_by != self.request.user:
            raise permissions.PermissionDenied("You can only delete your own resources.")
        instance.delete()


class MyResourcesView(generics.ListAPIView):
    """List resources uploaded by the current user"""
    serializer_class = ResourceSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Resource.objects.filter(uploaded_by=self.request.user).order_by('-upload_date')


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def download_resource(request, resource_id):
    """Download a resource (increment download count)"""
    resource = get_object_or_404(Resource, id=resource_id, status='approved')
    
    # Increment download count
    Resource.objects.filter(id=resource_id).update(downloads=F('downloads') + 1)
    
    # Track user interaction
    UserInteraction.objects.create(
        user=request.user,
        resource=resource,
        interaction_type='download'
    )
    
    return Response({
        'message': 'Download recorded',
        'download_url': resource.file.url if resource.file else resource.url
    })


class ResourceRatingView(generics.CreateAPIView):
    """Rate a resource"""
    serializer_class = RatingSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        resource = get_object_or_404(Resource, id=self.kwargs['resource_id'])
        context['resource'] = resource
        return context
    
    def create(self, request, *args, **kwargs):
        resource = get_object_or_404(Resource, id=kwargs['resource_id'])
        
        # Track user interaction
        UserInteraction.objects.create(
            user=request.user,
            resource=resource,
            interaction_type='rate',
            rating_value=request.data.get('score')
        )
        
        return super().create(request, *args, **kwargs)


class ResourceReviewListCreateView(generics.ListCreateAPIView):
    """List reviews for a resource or create a new review"""
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        resource_id = self.kwargs['resource_id']
        return Review.objects.filter(resource_id=resource_id).order_by('-timestamp')
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        resource = get_object_or_404(Resource, id=self.kwargs['resource_id'])
        context['resource'] = resource
        return context
    
    def create(self, request, *args, **kwargs):
        resource = get_object_or_404(Resource, id=kwargs['resource_id'])
        
        # Track user interaction
        UserInteraction.objects.create(
            user=request.user,
            resource=resource,
            interaction_type='review'
        )
        
        return super().create(request, *args, **kwargs)


@api_view(['POST', 'DELETE'])
@permission_classes([permissions.IsAuthenticated])
def bookmark_resource(request, resource_id):
    """Bookmark or unbookmark a resource"""
    resource = get_object_or_404(Resource, id=resource_id, status='approved')
    
    if request.method == 'POST':
        bookmark, created = Bookmark.objects.get_or_create(
            user=request.user,
            resource=resource
        )
        
        if created:
            # Track user interaction
            UserInteraction.objects.create(
                user=request.user,
                resource=resource,
                interaction_type='bookmark'
            )
            return Response({'message': 'Resource bookmarked'})
        else:
            return Response({'message': 'Resource already bookmarked'})
    
    elif request.method == 'DELETE':
        try:
            bookmark = Bookmark.objects.get(user=request.user, resource=resource)
            bookmark.delete()
            return Response({'message': 'Bookmark removed'})
        except Bookmark.DoesNotExist:
            return Response({'error': 'Resource not bookmarked'}, status=status.HTTP_400_BAD_REQUEST)


class BookmarkListView(generics.ListAPIView):
    """List user's bookmarked resources"""
    serializer_class = BookmarkSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Bookmark.objects.filter(user=self.request.user).order_by('-timestamp')


class ProgressUpdateView(generics.UpdateAPIView):
    """Update progress on a resource"""
    serializer_class = ProgressSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        resource = get_object_or_404(Resource, id=self.kwargs['resource_id'])
        progress, created = Progress.objects.get_or_create(
            user=self.request.user,
            resource=resource
        )
        return progress


class ProgressListView(generics.ListAPIView):
    """List user's progress on resources"""
    serializer_class = ProgressSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Progress.objects.filter(user=self.request.user).order_by('-last_accessed')


# Resource type specific views
class VideoResourcesView(generics.ListAPIView):
    """List video resources"""
    serializer_class = ResourceSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Resource.objects.filter(resource_type='video', status='approved').order_by('-upload_date')


class DocumentResourcesView(generics.ListAPIView):
    """List document resources"""
    serializer_class = ResourceSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Resource.objects.filter(resource_type='document', status='approved').order_by('-upload_date')


class QuizResourcesView(generics.ListAPIView):
    """List quiz resources"""
    serializer_class = ResourceSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Resource.objects.filter(resource_type='quiz', status='approved').order_by('-upload_date')


# Admin views for resource moderation
class PendingResourcesView(generics.ListAPIView):
    """List pending resources (admin only)"""
    serializer_class = ResourceSerializer
    permission_classes = [permissions.IsAdminUser]
    
    def get_queryset(self):
        return Resource.objects.filter(status='pending').order_by('-upload_date')


@api_view(['POST'])
@permission_classes([permissions.IsAdminUser])
def approve_resource(request, resource_id):
    """Approve a pending resource"""
    resource = get_object_or_404(Resource, id=resource_id, status='pending')
    resource.status = 'approved'
    resource.save()
    return Response({'message': 'Resource approved'})


@api_view(['POST'])
@permission_classes([permissions.IsAdminUser])
def reject_resource(request, resource_id):
    """Reject a pending resource"""
    resource = get_object_or_404(Resource, id=resource_id, status='pending')
    resource.status = 'rejected'
    resource.save()
    return Response({'message': 'Resource rejected'})
