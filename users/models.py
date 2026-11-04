from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class User(AbstractUser):
    """Extended user model with additional fields"""
    USER_TYPE_CHOICES = [
        ('student', 'Student'),
        ('educator', 'Educator'),
    ]
    
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    bio = models.TextField(max_length=500, blank=True)
    
    def __str__(self):
        return f"{self.username} ({self.get_user_type_display()})"


class Subject(models.Model):
    """Subject categories for educational content"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['name']


class GradeLevel(models.Model):
    """Grade levels for educational content"""
    name = models.CharField(max_length=50, unique=True)
    order = models.PositiveIntegerField(unique=True)  # For ordering (1, 2, 3, etc.)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['order']


class Tag(models.Model):
    """Tags for more granular categorization"""
    name = models.CharField(max_length=50, unique=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['name']


class Profile(models.Model):
    """Extended profile information for users"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    institution = models.CharField(max_length=200, blank=True)
    grade_level = models.ForeignKey(GradeLevel, on_delete=models.SET_NULL, null=True, blank=True)
    qualifications = models.TextField(blank=True)  # For educators
    subjects_taught = models.ManyToManyField(Subject, blank=True)  # For educators
    interests = models.ManyToManyField(Subject, related_name='interested_users', blank=True)
    
    def __str__(self):
        return f"{self.user.username}'s Profile"


class UserConnection(models.Model):
    """Model to handle user connections/following"""
    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name='following')
    following = models.ForeignKey(User, on_delete=models.CASCADE, related_name='followers')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('follower', 'following')
    
    def __str__(self):
        return f"{self.follower.username} follows {self.following.username}"
