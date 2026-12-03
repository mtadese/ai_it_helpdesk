import json
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST
from .models import Conversation, Message, SupportTicket
from .services.ollama_service import generate_reply, OllamaError


@login_required
def chat_page(request):
    conversations = Conversation.objects.filter(user=request.user)[:30]
    return render(request, "helpdesk/chat.html", {"conversations": conversations})


#apply navigation link to conversations on Helpesk dashboard
@login_required
def conversation_detail(request, conversation_id):
    # Retrieve the conversation belonging to the logged-in user
    conversation = get_object_or_404(
        Conversation,
        id=conversation_id,
        user=request.user
    )

    # Retrieve the user's recent conversations for the chat sidebar
    conversations = Conversation.objects.filter(
        user=request.user
    )[:30]

    return render(
        request,
        "helpdesk/chat.html",
        {
            "conversations": conversations,
            "initial_conversation_id": conversation.id,
        }
    )



@login_required
@require_POST
def new_conversation(request):
    conversation = Conversation.objects.create(user=request.user)
    return JsonResponse({"conversation_id": conversation.id})

@login_required
@require_POST
def send_message(request, conversation_id):
    conversation = get_object_or_404(Conversation, id=conversation_id, user=request.user)
    try:
        body = json.loads(request.body.decode("utf-8"))
        user_text = body.get("message", "").strip()
    except (json.JSONDecodeError, UnicodeDecodeError, AttributeError):
        return JsonResponse({"error": "Invalid request."}, status=400)
    if not user_text:
        return JsonResponse({"error": "Please enter a message."}, status=400)
    if len(user_text) > 4000:
        return JsonResponse({"error": "Message is too long (maximum 4,000 characters)."}, status=400)

    Message.objects.create(conversation=conversation, role="user", content=user_text)
    recent = list(conversation.messages.order_by("-created_at")[:12])
    history = [{"role": m.role, "content": m.content} for m in reversed(recent)]
    try:
        answer = generate_reply(history)
    except OllamaError as exc:
        return JsonResponse({"error": str(exc)}, status=503)

    Message.objects.create(conversation=conversation, role="assistant", content=answer)
    if conversation.title == "IT support conversation":
        conversation.title = user_text[:70]
    conversation.save(update_fields=["title", "updated_at"])
    return JsonResponse({"reply": answer, "conversation_id": conversation.id})

@login_required
def conversation_messages(request, conversation_id):
    conversation = get_object_or_404(Conversation, id=conversation_id, user=request.user)
    messages = conversation.messages.values("role", "content", "created_at")
    return JsonResponse({"messages": [
        {"role": m["role"], "content": m["content"], "created_at": m["created_at"].isoformat()}
        for m in messages
    ]})

@login_required
@require_POST
def escalate_ticket(request, conversation_id):
    conversation = get_object_or_404(Conversation, id=conversation_id, user=request.user)
    try:
        body = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "Invalid request."}, status=400)
    subject = body.get("subject", "IT support escalation").strip()[:180]
    description = body.get("description", "").strip()[:5000]
    priority = body.get("priority", "medium")
    if priority not in dict(SupportTicket.PRIORITY_CHOICES):
        priority = "medium"
    if not description:
        description = "User requested human IT support. Please review the linked conversation."
    ticket = SupportTicket.objects.create(
        conversation=conversation, created_by=request.user, subject=subject,
        description=description, priority=priority,
    )
    conversation.status = "escalated"
    conversation.save(update_fields=["status", "updated_at"])
    return JsonResponse({"ticket_id": ticket.id, "message": "Your request has been submitted to the IT support queue."})
