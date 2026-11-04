from django.db import models
from users.models import User, Subject
from resources.models import Resource


class ForumThread(models.Model):
    """Discussion forum threads"""
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='forum_threads')
    created_at = models.DateTimeField(auto_now_add=True)
    last_activity = models.DateTimeField(auto_now=True)
    subject = models.ForeignKey(Subject, on_delete=models.SET_NULL, null=True, blank=True)
    is_pinned = models.BooleanField(default=False)
    is_locked = models.BooleanField(default=False)
    views = models.PositiveIntegerField(default=0)
    
    def __str__(self):
        return self.title
    
    class Meta:
        ordering = ['-is_pinned', '-last_activity']


class Comment(models.Model):
    """Comments for both forum threads and resources"""
    parent_comment = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    last_edited = models.DateTimeField(auto_now=True)
    
    # Either forum_thread OR resource should be set, not both
    forum_thread = models.ForeignKey(ForumThread, on_delete=models.CASCADE, null=True, blank=True, related_name='comments')
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, null=True, blank=True, related_name='comments')
    
    # Moderation fields
    is_edited = models.BooleanField(default=False)
    is_deleted = models.BooleanField(default=False)
    
    def __str__(self):
        if self.forum_thread:
            return f"Comment by {self.user.username} on {self.forum_thread.title}"
        elif self.resource:
            return f"Comment by {self.user.username} on {self.resource.title}"
        else:
            return f"Comment by {self.user.username}"
    
    class Meta:
        ordering = ['timestamp']


class Group(models.Model):
    """Group collaboration spaces"""
    name = models.CharField(max_length=100)
    description = models.TextField()
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_groups')
    members = models.ManyToManyField(User, through='GroupMembership', related_name='collaboration_groups')
    created_at = models.DateTimeField(auto_now_add=True)
    is_private = models.BooleanField(default=False)
    max_members = models.PositiveIntegerField(default=50)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['name']


class GroupMembership(models.Model):
    """Membership details for groups"""
    ROLE_CHOICES = [
        ('admin', 'Administrator'),
        ('moderator', 'Moderator'),
        ('member', 'Member'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    group = models.ForeignKey(Group, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='member')
    joined_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'group')
    
    def __str__(self):
        return f"{self.user.username} in {self.group.name} as {self.role}"


class GroupPost(models.Model):
    """Posts within groups"""
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='posts')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    last_edited = models.DateTimeField(auto_now=True)
    is_pinned = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.title} in {self.group.name}"
    
    class Meta:
        ordering = ['-is_pinned', '-created_at']


class GroupResource(models.Model):
    """Resources shared within groups"""
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='shared_resources')
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE)
    shared_by = models.ForeignKey(User, on_delete=models.CASCADE)
    shared_at = models.DateTimeField(auto_now_add=True)
    note = models.TextField(blank=True)  # Optional note when sharing
    
    class Meta:
        unique_together = ('group', 'resource')
    
    def __str__(self):
        return f"{self.resource.title} shared in {self.group.name}"
