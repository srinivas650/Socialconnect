from django.urls import path
from . import views

urlpatterns = [
    # Posts
    path('', views.list_posts, name="list_posts"),
    path('create/', views.create_post, name="create_post"),
    path('<int:post_id>/', views.get_post, name="get_post"),
    path('<int:post_id>/update/', views.update_post, name="update_post"),
    path('<int:post_id>/delete/', views.delete_post, name="delete_post"),

    # Follow
    path('users/<int:user_id>/follow/', views.follow_user, name="follow_user"),
    path('users/<int:user_id>/unfollow/', views.unfollow_user, name="unfollow_user"),
    path('users/<int:user_id>/followers/', views.list_followers, name="list_followers"),
    path('users/<int:user_id>/following/', views.list_following, name="list_following"),

    # Likes
    path('<int:post_id>/like/', views.like_post, name="like_post"),
    path('<int:post_id>/unlike/', views.unlike_post, name="unlike_post"),

    # Comments
    path('<int:post_id>/comments/', views.list_comments, name="list_comments"),
    path('<int:post_id>/comment/', views.comment_post, name="comment_post"),
]
