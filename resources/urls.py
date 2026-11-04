from django.urls import path
from . import views

app_name = 'resources'

urlpatterns = [
    # Resource CRUD
    path('', views.ResourceListCreateView.as_view(), name='resource_list_create'),
    path('<int:pk>/', views.ResourceDetailView.as_view(), name='resource_detail'),
    path('my-resources/', views.MyResourcesView.as_view(), name='my_resources'),
    
    # Resource interactions
    path('<int:resource_id>/download/', views.download_resource, name='download_resource'),
    path('<int:resource_id>/rate/', views.ResourceRatingView.as_view(), name='rate_resource'),
    path('<int:resource_id>/reviews/', views.ResourceReviewListCreateView.as_view(), name='resource_reviews'),
    path('<int:resource_id>/bookmark/', views.bookmark_resource, name='bookmark_resource'),
    path('<int:resource_id>/progress/', views.ProgressUpdateView.as_view(), name='update_progress'),
    
    # User-specific views
    path('bookmarks/', views.BookmarkListView.as_view(), name='bookmarks'),
    path('progress/', views.ProgressListView.as_view(), name='progress_list'),
    
    # Resource type specific
    path('videos/', views.VideoResourcesView.as_view(), name='video_resources'),
    path('documents/', views.DocumentResourcesView.as_view(), name='document_resources'),
    path('quizzes/', views.QuizResourcesView.as_view(), name='quiz_resources'),
    
    # Admin moderation
    path('pending/', views.PendingResourcesView.as_view(), name='pending_resources'),
    path('<int:resource_id>/approve/', views.approve_resource, name='approve_resource'),
    path('<int:resource_id>/reject/', views.reject_resource, name='reject_resource'),
]

