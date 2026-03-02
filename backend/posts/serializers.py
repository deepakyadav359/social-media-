from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import Post

User = get_user_model()


class PostSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = ['id', 'user', 'image', 'description', 'likes', 'dislikes', 'created_at']
        read_only_fields = ['id', 'user', 'likes', 'dislikes', 'created_at']

    def create(self, validated_data):
        request = self.context.get('request')
        validated_data['user'] = request.user
        return super().create(validated_data)
