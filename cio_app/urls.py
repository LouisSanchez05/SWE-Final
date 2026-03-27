from django.urls import path

from . import views

urlpatterns = [
    path("profile/", views.profile, name="profile"),
    path("profile/edit/", views.edit_profile, name="edit_profile"), 
    path("clubs/", views.club_list, name="club_list"),
    path("clubs/<int:club_id>/edit/", views.edit_club, name="edit_club"),
    path("clubs/<int:club_id>/", views.view_club, name="view_club"),
    path("create/", views.create_club, name="create_club"),
    # path("test/", views.test, name="test"),
]