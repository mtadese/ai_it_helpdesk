from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from helpdesk.models import Conversation, SupportTicket
@login_required
def index(request):
    conversations = Conversation.objects.filter(user=request.user)
    return render(request, "dashboard/index.html", {
        "conversation_count": conversations.count(),
        "open_count": conversations.filter(status="open").count(),
        "ticket_count": SupportTicket.objects.filter(created_by=request.user).count(),
        "recent_conversations": conversations[:5],
    })
