from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import generics

from .models import Post, PostReaction
from .serializers import PostSerializer


class PostListCreateView(generics.ListCreateAPIView):
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Return only current user's posts
        return Post.objects.filter(user=self.request.user).order_by('-created_at')

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['request'] = self.request
        return ctx


class PostLikeToggleView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request, pk):
        action = (request.data.get('action') or '').lower()
        if action not in ['like', 'dislike']:
            return Response({'detail': "Invalid action. Use 'like' or 'dislike'."}, status=status.HTTP_400_BAD_REQUEST)

        post = get_object_or_404(Post, pk=pk)
        reaction_value = PostReaction.LIKE if action == 'like' else PostReaction.DISLIKE

        try:
            reaction = PostReaction.objects.get(post=post, user=request.user)
            if reaction.value == reaction_value:
                # toggle off
                if reaction.value == PostReaction.LIKE and post.likes > 0:
                    post.likes -= 1
                elif reaction.value == PostReaction.DISLIKE and post.dislikes > 0:
                    post.dislikes -= 1
                reaction.delete()
                post.save(update_fields=['likes', 'dislikes'])
                return Response({'message': f"Removed {action}", 'likes': post.likes, 'dislikes': post.dislikes})
            else:
                # switch reaction
                if reaction.value == PostReaction.LIKE and post.likes > 0:
                    post.likes -= 1
                if reaction.value == PostReaction.DISLIKE and post.dislikes > 0:
                    post.dislikes -= 1
                reaction.value = reaction_value
                reaction.save(update_fields=['value'])
                if reaction_value == PostReaction.LIKE:
                    post.likes += 1
                else:
                    post.dislikes += 1
                post.save(update_fields=['likes', 'dislikes'])
                return Response({'message': f"Switched to {action}", 'likes': post.likes, 'dislikes': post.dislikes})
        except PostReaction.DoesNotExist:
            # create new reaction
            PostReaction.objects.create(post=post, user=request.user, value=reaction_value)
            if reaction_value == PostReaction.LIKE:
                post.likes += 1
            else:
                post.dislikes += 1
            post.save(update_fields=['likes', 'dislikes'])
            return Response({'message': f"Added {action}", 'likes': post.likes, 'dislikes': post.dislikes})


class PostDetailView(generics.DestroyAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = PostSerializer

    def get_queryset(self):
        return Post.objects.filter(user=self.request.user)
