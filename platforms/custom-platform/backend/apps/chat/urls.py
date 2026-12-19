from django.urls import path

from . import views

app_name = "chat"

urlpatterns = [
    path("", views.inbox, name="inbox"),
    path("unread/", views.inbox_unread, name="inbox_unread"),
    path("<int:pk>/", views.conversation_detail, name="conversation"),
    path("<int:pk>/messages/", views.conversation_messages, name="conversation_messages"),
    path(
        "<int:pk>/messages/since/",
        views.conversation_messages_since,
        name="conversation_messages_since",
    ),
    path("<int:pk>/send/", views.send_message, name="send_message"),
    path("<int:pk>/read/", views.mark_read, name="mark_read"),
    path("<int:pk>/upload/", views.upload_attachment, name="upload_attachment"),
    path("course/<slug:slug>/start/", views.start_course_conversation, name="start_course"),
    path(
        "workspace/<uuid:workspace_id>/start/",
        views.start_workspace_conversation,
        name="start_workspace",
    ),
]