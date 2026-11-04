from rest_framework import serializers
from django.db.models import Avg
from .models import Resource, Rating, Review, Bookmark, Progress
from users.models import User, Subject, GradeLevel, Tag
from users.serializers import UserSerializer, SubjectSerializer, GradeLevelSerializer, TagSerializer


class ResourceSerializer(serializers.ModelSerializer):
    uploaded_by = UserSerializer(read_only=True)
    subject = SubjectSerializer(read_only=True)
    grade_level = GradeLevelSerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    
    # Write-only fields for creating/updating
    subject_id = serializers.PrimaryKeyRelatedField(
        queryset=Subject.objects.all(), write_only=True, source='subject'
    )
    grade_level_id = serializers.PrimaryKeyRelatedField(
        queryset=GradeLevel.objects.all(), write_only=True, source='grade_level'
    )
    tag_ids = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(), many=True, write_only=True, source='tags', required=False
    )
    
    # Additional computed fields
    rating_count = serializers.SerializerMethodField()
    review_count = serializers.SerializerMethodField()
    user_rating = serializers.SerializerMethodField()
    is_bookmarked = serializers.SerializerMethodField()
    user_progress = serializers.SerializerMethodField()
    
    class Meta:
        model = Resource
        fields = [
            'id', 'title', 'description', 'uploaded_by', 'resource_type',
            'file', 'url', 'upload_date', 'last_updated', 'status',
            'views', 'downloads', 'average_rating', 'subject', 'grade_level',
            'tags', 'subject_id', 'grade_level_id', 'tag_ids',
            'rating_count', 'review_count', 'user_rating', 'is_bookmarked',
            'user_progress'
        ]
        read_only_fields = ['id', 'uploaded_by', 'upload_date', 'last_updated', 'views', 'downloads', 'average_rating']
    
    def get_rating_count(self, obj):
        return obj.ratings.count()
    
    def get_review_count(self, obj):
        return obj.reviews.count()
    
    def get_user_rating(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            try:
                rating = obj.ratings.get(user=request.user)
                return rating.score
            except Rating.DoesNotExist:
                return None
        return None
    
    def get_is_bookmarked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.bookmark_set.filter(user=request.user).exists()
        return False
    
    def get_user_progress(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            try:
                progress = obj.progress_set.get(user=request.user)
                return {
                    'percentage': progress.progress_percentage,
                    'completed': progress.completed,
                    'last_accessed': progress.last_accessed
                }
            except Progress.DoesNotExist:
                return None
        return None
    
    def create(self, validated_data):
        request = self.context.get('request')
        validated_data['uploaded_by'] = request.user
        return super().create(validated_data)


class ResourceCreateSerializer(serializers.ModelSerializer):
    """Simplified serializer for resource creation"""
    subject_id = serializers.PrimaryKeyRelatedField(
        queryset=Subject.objects.all(), source='subject'
    )
    grade_level_id = serializers.PrimaryKeyRelatedField(
        queryset=GradeLevel.objects.all(), source='grade_level'
    )
    tag_ids = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(), many=True, source='tags', required=False
    )
    
    class Meta:
        model = Resource
        fields = [
            'title', 'description', 'resource_type', 'file', 'url',
            'subject_id', 'grade_level_id', 'tag_ids'
        ]
    
    def validate(self, attrs):
        # Ensure either file or url is provided, not both
        file = attrs.get('file')
        url = attrs.get('url')
        
        if not file and not url:
            raise serializers.ValidationError("Either file or URL must be provided.")
        
        if file and url:
            raise serializers.ValidationError("Provide either file or URL, not both.")
        
        return attrs
    
    def create(self, validated_data):
        request = self.context.get('request')
        validated_data['uploaded_by'] = request.user
        return super().create(validated_data)


class ResourceUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating resources"""
    subject_id = serializers.PrimaryKeyRelatedField(
        queryset=Subject.objects.all(), source='subject', required=False
    )
    grade_level_id = serializers.PrimaryKeyRelatedField(
        queryset=GradeLevel.objects.all(), source='grade_level', required=False
    )
    tag_ids = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(), many=True, source='tags', required=False
    )
    
    class Meta:
        model = Resource
        fields = [
            'title', 'description', 'resource_type', 'file', 'url',
            'subject_id', 'grade_level_id', 'tag_ids'
        ]


class RatingSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Rating
        fields = ['id', 'user', 'score', 'timestamp']
        read_only_fields = ['id', 'user', 'timestamp']
    
    def create(self, validated_data):
        request = self.context.get('request')
        resource = self.context.get('resource')
        validated_data['user'] = request.user
        validated_data['resource'] = resource
        
        # Update or create rating
        rating, created = Rating.objects.update_or_create(
            user=request.user,
            resource=resource,
            defaults={'score': validated_data['score']}
        )
        
        # Update resource average rating
        avg_rating = resource.ratings.aggregate(avg=Avg('score'))['avg']
        resource.average_rating = avg_rating or 0
        resource.save()
        
        return rating


class ReviewSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Review
        fields = ['id', 'user', 'comment', 'timestamp']
        read_only_fields = ['id', 'user', 'timestamp']
    
    def create(self, validated_data):
        request = self.context.get('request')
        resource = self.context.get('resource')
        validated_data['user'] = request.user
        validated_data['resource'] = resource
        return super().create(validated_data)


class BookmarkSerializer(serializers.ModelSerializer):
    resource = ResourceSerializer(read_only=True)
    
    class Meta:
        model = Bookmark
        fields = ['id', 'resource', 'timestamp']
        read_only_fields = ['id', 'timestamp']


class ProgressSerializer(serializers.ModelSerializer):
    resource = ResourceSerializer(read_only=True)
    
    class Meta:
        model = Progress
        fields = ['id', 'resource', 'progress_percentage', 'completed', 'last_accessed']
        read_only_fields = ['id', 'last_accessed']
    
    def update(self, instance, validated_data):
        # Auto-mark as completed if progress is 100%
        if validated_data.get('progress_percentage') == 100:
            validated_data['completed'] = True
        return super().update(instance, validated_data)

