from django.urls import path

from . import views

urlpatterns = [
    path("profile/", views.profile, name="profile"),
    path("profile/edit/", views.edit_profile, name="edit_profile"), 
    path("clubs/", views.club_list, name="club_list"),
    path("clubs/<int:club_id>/bookmark/", views.toggle_bookmark, name="toggle_bookmark"),
    path("clubs/<int:club_id>/edit/", views.edit_club, name="edit_club"),
    path("clubs/<int:club_id>/", views.view_club, name="view_club"),
    path("create/", views.create_club, name="create_club"),
    path("user_admin/", views.user_admin, name="user_admin"),
    # path("test/", views.test, name="test"),
    path("clubs/<int:club_id>/apply/", views.apply_to_club, name="apply_to_club"),
    path("clubs/<int:club_id>/applications/", views.view_club_applications, name="view_club_applications"),
    path("clubs/<int:club_id>/applications/settings/", views.manage_application_settings, name="manage_application_settings"),
    path("applications/<int:application_id>/<str:status>/", views.update_application_status, name="update_application_status"),
    path("chat/", views.chat_home, name="chat_home"), # user inbox
    path("chat/club/<int:club_id>/", views.chat_home, name="club_chat_home"),  # club inbox
    path("chat/<int:convo_id>/", views.load_chat, name="load_chat"),
    path("messages/<int:convo_id>/", views.message_list, name="message_list"),
    path("send/<int:convo_id>/", views.send_message, name="send_message"),
    path("club/start_conversation/<int:club_id>/", views.start_conversation, name="start_conversation"),
    path("club/start_conversation/<int:club_id>/<int:user_id>/", views.start_conversation_applicant, name="start_conversation_applicant"),
]