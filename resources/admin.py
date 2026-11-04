from django.contrib import admin
from .models import Resource, Rating, Review, Bookmark, Progress


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ['title', 'uploaded_by', 'resource_type', 'subject', 'grade_level', 'status', 'upload_date', 'views', 'downloads', 'average_rating']
    list_filter = ['resource_type', 'status', 'subject', 'grade_level', 'upload_date']
    search_fields = ['title', 'description', 'uploaded_by__username']
    filter_horizontal = ['tags']
    readonly_fields = ['upload_date', 'last_updated', 'views', 'downloads', 'average_rating']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'uploaded_by', 'resource_type')
        }),
        ('Content', {
            'fields': ('file', 'url')
        }),
        ('Categorization', {
            'fields': ('subject', 'grade_level', 'tags')
        }),
        ('Status & Metrics', {
            'fields': ('status', 'views', 'downloads', 'average_rating', 'upload_date', 'last_updated')
        }),
    )
    
    actions = ['approve_resources', 'reject_resources']
    
    def approve_resources(self, request, queryset):
        updated = queryset.update(status='approved')
        self.message_user(request, f'{updated} resources approved.')
    approve_resources.short_description = "Approve selected resources"
    
    def reject_resources(self, request, queryset):
        updated = queryset.update(status='rejected')
        self.message_user(request, f'{updated} resources rejected.')
    reject_resources.short_description = "Reject selected resources"


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ['resource', 'user', 'score', 'timestamp']
    list_filter = ['score', 'timestamp']
    search_fields = ['resource__title', 'user__username']
    raw_id_fields = ['resource', 'user']


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['resource', 'user', 'comment_preview', 'timestamp']
    list_filter = ['timestamp']
    search_fields = ['resource__title', 'user__username', 'comment']
    raw_id_fields = ['resource', 'user']
    
    def comment_preview(self, obj):
        return obj.comment[:50] + '...' if len(obj.comment) > 50 else obj.comment
    comment_preview.short_description = 'Comment Preview'


@admin.register(Bookmark)
class BookmarkAdmin(admin.ModelAdmin):
    list_display = ['user', 'resource', 'timestamp']
    list_filter = ['timestamp']
    search_fields = ['user__username', 'resource__title']
    raw_id_fields = ['user', 'resource']


@admin.register(Progress)
class ProgressAdmin(admin.ModelAdmin):
    list_display = ['user', 'resource', 'progress_percentage', 'completed', 'last_accessed']
    list_filter = ['completed', 'last_accessed']
    search_fields = ['user__username', 'resource__title']
    raw_id_fields = ['user', 'resource']
