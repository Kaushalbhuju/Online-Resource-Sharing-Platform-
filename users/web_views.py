from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from .models import User, Profile, Subject, GradeLevel
from .serializers import UserRegistrationSerializer


def register_view(request):
    """User registration view"""
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        user_type = request.POST.get('user_type')
        
        # Validation
        if password != password_confirm:
            messages.error(request, "Passwords don't match.")
            return render(request, 'users/register.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return render(request, 'users/register.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return render(request, 'users/register.html')
        
        try:
            # Create user
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                user_type=user_type
            )
            
            # Create profile
            Profile.objects.create(user=user)
            
            messages.success(request, "Account created successfully! Please log in.")
            return redirect('users:login')
            
        except Exception as e:
            messages.error(request, f"Error creating account: {str(e)}")
    
    return render(request, 'users/register.html')


def login_view(request):
    """User login view"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.get_full_name() or user.username}!")
            
            # Redirect to next page or home
            next_page = request.GET.get('next', 'home')
            return redirect(next_page)
        else:
            messages.error(request, "Invalid username or password.")
    
    return render(request, 'users/login.html')


def logout_view(request):
    """User logout view"""
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('home')


@login_required
def profile_view(request):
    """User profile view"""
    profile, created = Profile.objects.get_or_create(user=request.user)
    subjects = Subject.objects.all()
    grade_levels = GradeLevel.objects.all()
    
    if request.method == 'POST':
        # Update user basic info
        request.user.first_name = request.POST.get('first_name', '')
        request.user.last_name = request.POST.get('last_name', '')
        request.user.bio = request.POST.get('bio', '')
        request.user.save()
        
        # Update profile
        profile.institution = request.POST.get('institution', '')
        profile.qualifications = request.POST.get('qualifications', '')
        
        # Handle grade level
        grade_level_id = request.POST.get('grade_level')
        if grade_level_id:
            try:
                profile.grade_level = GradeLevel.objects.get(id=grade_level_id)
            except GradeLevel.DoesNotExist:
                pass
        
        profile.save()
        
        # Handle subjects taught (for educators)
        if request.user.user_type == 'educator':
            subject_ids = request.POST.getlist('subjects_taught')
            profile.subjects_taught.set(subject_ids)
        
        # Handle interests
        interest_ids = request.POST.getlist('interests')
        profile.interests.set(interest_ids)
        
        messages.success(request, "Profile updated successfully!")
        return redirect('users:profile')
    
    context = {
        'profile': profile,
        'subjects': subjects,
        'grade_levels': grade_levels,
    }
    return render(request, 'users/profile.html', context)

