from django.db import models
from users.models import User, Subject
from resources.models import Resource


class PlagiarismReport(models.Model):
    """Stores results of plagiarism checks"""
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name='plagiarism_reports')
    detected_text = models.TextField()
    source_url = models.URLField(blank=True, null=True)
    source_title = models.CharField(max_length=200, blank=True)
    similarity_score = models.DecimalField(max_digits=5, decimal_places=2)  # Percentage
    timestamp = models.DateTimeField(auto_now_add=True)
    is_reviewed = models.BooleanField(default=False)
    reviewer_notes = models.TextField(blank=True)
    
    def __str__(self):
        return f"Plagiarism report for {self.resource.title} - {self.similarity_score}%"
    
    class Meta:
        ordering = ['-similarity_score', '-timestamp']


class TrendingTopic(models.Model):
    """Stores identified trending topics"""
    topic_name = models.CharField(max_length=100)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, null=True, blank=True)
    score = models.DecimalField(max_digits=10, decimal_places=2)
    timestamp = models.DateTimeField(auto_now_add=True)
    period = models.CharField(max_length=20, default='daily')  # daily, weekly, monthly
    
    # Metrics that contribute to trending score
    search_count = models.PositiveIntegerField(default=0)
    view_count = models.PositiveIntegerField(default=0)
    upload_count = models.PositiveIntegerField(default=0)
    discussion_count = models.PositiveIntegerField(default=0)
    
    def __str__(self):
        return f"{self.topic_name} - Score: {self.score}"
    
    class Meta:
        ordering = ['-score', '-timestamp']
        unique_together = ('topic_name', 'period', 'timestamp')


class UserRecommendation(models.Model):
    """Stores personalized recommendations for users"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recommendations')
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE)
    score = models.DecimalField(max_digits=5, decimal_places=2)
    reason = models.CharField(max_length=200)  # Why this was recommended
    timestamp = models.DateTimeField(auto_now_add=True)
    is_clicked = models.BooleanField(default=False)
    is_dismissed = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Recommendation for {self.user.username}: {self.resource.title}"
    
    class Meta:
        ordering = ['-score', '-timestamp']
        unique_together = ('user', 'resource')


class UserInteraction(models.Model):
    """Tracks user interactions for recommendation algorithm"""
    INTERACTION_TYPES = [
        ('view', 'View'),
        ('download', 'Download'),
        ('bookmark', 'Bookmark'),
        ('rate', 'Rate'),
        ('review', 'Review'),
        ('share', 'Share'),
        ('search', 'Search'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='interactions')
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, null=True, blank=True)
    interaction_type = models.CharField(max_length=20, choices=INTERACTION_TYPES)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    # Additional context
    search_query = models.CharField(max_length=200, blank=True)  # For search interactions
    rating_value = models.PositiveIntegerField(null=True, blank=True)  # For rating interactions
    duration = models.PositiveIntegerField(null=True, blank=True)  # Time spent (in seconds)
    
    def __str__(self):
        if self.resource:
            return f"{self.user.username} {self.interaction_type} {self.resource.title}"
        else:
            return f"{self.user.username} {self.interaction_type}"
    
    class Meta:
        ordering = ['-timestamp']


class SearchQuery(models.Model):
    """Tracks search queries for trend analysis"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    query = models.CharField(max_length=200)
    timestamp = models.DateTimeField(auto_now_add=True)
    results_count = models.PositiveIntegerField(default=0)
    clicked_resource = models.ForeignKey(Resource, on_delete=models.SET_NULL, null=True, blank=True)
    
    def __str__(self):
        return f"Search: {self.query}"
    
    class Meta:
        ordering = ['-timestamp']
