from django.urls import path
from . import views
urlpatterns = [
    path("", views.chat_page, name="chat"),
    path("new/", views.new_conversation, name="new_conversation"),
    path("<int:conversation_id>/messages/", views.send_message, name="send_message"),
    path("<int:conversation_id>/history/", views.conversation_messages, name="conversation_messages"),
    path("<int:conversation_id>/escalate/", views.escalate_ticket, name="escalate_ticket"),

    #update to add navigation link to conversations on Helpdesk dashboard
    path("<int:conversation_id>/", views.conversation_detail, name="conversation_detail"),
]
