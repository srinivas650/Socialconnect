from django.db import models
from django.conf import settings

class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    bio = models.CharField(max_length=160, blank=True)
    avatar_url = models.URLField(blank=True, null=True)  
    website = models.URLField(blank=True, null=True)
    location = models.CharField(max_length=100, blank=True)

    PUBLIC = "public"
    PRIVATE = "private"
    FOLLOWERS_ONLY = "followers_only"

    VISIBILITY_CHOICES = [
        (PUBLIC, "Public"),
        (PRIVATE, "Private"),
        (FOLLOWERS_ONLY, "Followers Only"),
    ]
    visibility = models.CharField(
        max_length=20,
        choices=VISIBILITY_CHOICES,
        default=PUBLIC,
    )

   
    followers_count = models.IntegerField(default=0)
    following_count = models.IntegerField(default=0)
    posts_count = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.user.username}'s profile"
