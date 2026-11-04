from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    # Authentication
    path('register/', views.UserRegistrationView.as_view(), name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('change-password/', views.change_password, name='change_password'),
    
    # User profile
    path('profile/', views.UserProfileView.as_view(), name='profile'),
    path('profile/update/', views.UserUpdateView.as_view(), name='profile_update'),
    path('profile/details/', views.ProfileUpdateView.as_view(), name='profile_details'),
    
    # User discovery
    path('list/', views.UserListView.as_view(), name='user_list'),
    path('<int:pk>/', views.UserDetailView.as_view(), name='user_detail'),
    
    # User connections
    path('<int:user_id>/follow/', views.follow_user, name='follow_user'),
    path('<int:user_id>/unfollow/', views.unfollow_user, name='unfollow_user'),
    path('following/', views.FollowingListView.as_view(), name='following'),
    path('followers/', views.FollowersListView.as_view(), name='followers'),
    
    # Reference data
    path('subjects/', views.SubjectListView.as_view(), name='subjects'),
    path('grade-levels/', views.GradeLevelListView.as_view(), name='grade_levels'),
    path('tags/', views.TagListView.as_view(), name='tags'),
]

