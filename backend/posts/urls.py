from django.urls import path
from .views import PostListCreateView, PostLikeToggleView, PostDetailView

urlpatterns = [
    path('posts', PostListCreateView.as_view(), name='posts'),
    path('posts/<int:pk>/like', PostLikeToggleView.as_view(), name='post-like-toggle'),
    path('posts/<int:pk>', PostDetailView.as_view(), name='post-detail'),
]
