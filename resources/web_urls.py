from django.urls import path
from . import web_views

app_name = 'resources'

urlpatterns = [
    path('browse/', web_views.browse_resources, name='browse'),
    path('upload/', web_views.upload_resource, name='upload'),
    path('my-resources/', web_views.my_resources, name='my_resources'),
    path('<int:resource_id>/', web_views.resource_detail, name='detail'),
    path('bookmarks/', web_views.bookmarks, name='bookmarks'),
]

