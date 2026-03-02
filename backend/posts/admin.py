from django.contrib import admin
from .models import Post, PostReaction


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'likes', 'dislikes', 'created_at')
    list_filter = ('created_at',)


@admin.register(PostReaction)
class PostReactionAdmin(admin.ModelAdmin):
    list_display = ('post', 'user', 'value', 'created_at')
    list_filter = ('value', 'created_at')
