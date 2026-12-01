from django.contrib import admin
from .models import Conversation, Message, SupportTicket
class MessageInline(admin.TabularInline):
    model = Message
    extra = 0
    readonly_fields = ("role", "content", "created_at")
@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "title", "status", "updated_at")
    list_filter = ("status", "created_at")
    search_fields = ("user__username", "title")
    inlines = [MessageInline]
@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ("id", "subject", "created_by", "priority", "status", "created_at")
    list_filter = ("priority", "status")
    search_fields = ("subject", "description")
