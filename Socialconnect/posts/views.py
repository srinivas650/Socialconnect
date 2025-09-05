from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User
from .models import Post, Follow, Like, Comment
from .serializers import PostSerializer, FollowSerializer, LikeSerializer, CommentSerializer
from supabase import create_client, Client
import os
from django.conf import settings

supabase: Client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)


# For Supabase
import magic # pip install python-magic
from supabase import create_client, Client
import os

# Setup Supabase client
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


# -------------------
# Helper: Upload Image
# -------------------
def upload_image(file):
    # Validate size (≤ 2MB)
    if file.size > 2 * 1024 * 1024:
        raise ValueError("Image size exceeds 2MB")

    # Validate type (JPEG/PNG)
    mime_type = magic.from_buffer(file.read(1024), mime=True)
    file.seek(0)
    if mime_type not in ["image/jpeg", "image/png"]:
        raise ValueError("Only JPEG/PNG images are allowed")

    file_name = f"posts/{file.name}"
    supabase.storage.from_("post-images").upload(file_name, file)
    return supabase.storage.from_("post-images").get_public_url(file_name)


# -------------------
# Post CRUD
# -------------------

# Create Post (with optional image)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_post(request):
    try:
        image_url = None
        if 'image' in request.FILES:  # Handle file upload
            image_url = upload_image(request.FILES['image'])

        data = request.data.copy()
        data['author'] = request.user.id
        if image_url:
            data['image_url'] = image_url

        serializer = PostSerializer(data=data)
        if serializer.is_valid():
            serializer.save(author=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    except ValueError as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


# Get Post
@api_view(['GET'])
def get_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, is_active=True)
    serializer = PostSerializer(post)
    return Response(serializer.data)


# Update Post (with optional new image)
@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def update_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, author=request.user, is_active=True)

    try:
        image_url = None
        if 'image' in request.FILES:
            image_url = upload_image(request.FILES['image'])

        data = request.data.copy()
        if image_url:
            data['image_url'] = image_url

        serializer = PostSerializer(post, data=data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    except ValueError as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


# Delete Own Post (soft delete)
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, author=request.user, is_active=True)
    post.is_active = False
    post.save()
    return Response({"message": "Post deleted"}, status=status.HTTP_204_NO_CONTENT)


# List All Posts (6 per page)
@api_view(['GET'])
def list_posts(request):
    posts = Post.objects.filter(is_active=True).order_by('-created_at')
    paginator = PageNumberPagination()
    paginator.page_size = 6
    result_page = paginator.paginate_queryset(posts, request)
    serializer = PostSerializer(result_page, many=True)
    return paginator.get_paginated_response(serializer.data)


# -------------------
# Follow System
# -------------------

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def follow_user(request, user_id):
    target = get_object_or_404(User, id=user_id)
    if request.user == target:
        return Response({"error": "You cannot follow yourself"}, status=400)
    follow, created = Follow.objects.get_or_create(follower=request.user, following=target)
    if not created:
        return Response({"message": "Already following"}, status=200)
    return Response({"message": f"You are now following {target.username}"}, status=201)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def unfollow_user(request, user_id):
    target = get_object_or_404(User, id=user_id)
    follow = Follow.objects.filter(follower=request.user, following=target)
    if follow.exists():
        follow.delete()
        return Response({"message": f"Unfollowed {target.username}"}, status=204)
    return Response({"error": "Not following"}, status=400)


@api_view(['GET'])
def list_followers(request, user_id):
    target = get_object_or_404(User, id=user_id)
    followers = target.followers.all()
    serializer = FollowSerializer(followers, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def list_following(request, user_id):
    target = get_object_or_404(User, id=user_id)
    following = target.following.all()
    serializer = FollowSerializer(following, many=True)
    return Response(serializer.data)


# -------------------
# Like System
# -------------------

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def like_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, is_active=True)
    like, created = Like.objects.get_or_create(user=request.user, post=post)
    if not created:
        return Response({"message": "Already liked"}, status=200)
    post.like_count += 1
    post.save()
    return Response({"message": "Post liked"}, status=201)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def unlike_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, is_active=True)
    like = Like.objects.filter(user=request.user, post=post)
    if like.exists():
        like.delete()
        post.like_count -= 1
        post.save()
        return Response({"message": "Post unliked"}, status=204)
    return Response({"error": "Not liked yet"}, status=400)


# -------------------
# Comment System
# -------------------

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def comment_post(request, post_id):
    post = get_object_or_404(Post, id=post_id, is_active=True)
    data = request.data.copy()
    data['user'] = request.user.id
    data['post'] = post.id
    serializer = CommentSerializer(data=data)
    if serializer.is_valid():
        serializer.save(user=request.user, post=post)
        post.comment_count += 1
        post.save()
        return Response(serializer.data, status=201)
    return Response(serializer.errors, status=400)


@api_view(['GET'])
def list_comments(request, post_id):
    post = get_object_or_404(Post, id=post_id, is_active=True)
    comments = post.comments.all().order_by('-created_at')
    serializer = CommentSerializer(comments, many=True)
    return Response(serializer.data)
