from rest_framework import serializers
from .models import Profile

class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = [
            "id", "user", "bio", "avatar_url", "website", "location",
            "visibility", "followers_count", "following_count", "posts_count"
        ]
        read_only_fields = ["id", "user", "followers_count", "following_count", "posts_count"]
