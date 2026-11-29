from django.db import models
from django.contrib.auth.models import User
from research.models import Company

class ChatConversation(models.Model):
    """
    Enterprise Chat Session grouping related messages between user and AI Copilot.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_conversations')
    company = models.ForeignKey(Company, on_delete=models.SET_NULL, null=True, blank=True, related_name='chat_conversations')
    title = models.CharField(max_length=255, default='New Research Conversation')
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.title} ({self.user.username})"


class ChatMessage(models.Model):
    """
    Individual message inside a ChatConversation with structured citations.
    """
    SENDER_USER = 'user'
    SENDER_ASSISTANT = 'assistant'
    SENDER_CHOICES = [
        (SENDER_USER, 'User'),
        (SENDER_ASSISTANT, 'AI Copilot'),
    ]

    conversation = models.ForeignKey(ChatConversation, on_delete=models.CASCADE, related_name='messages')
    sender = models.CharField(max_length=20, choices=SENDER_CHOICES, default=SENDER_USER)
    content = models.TextField(help_text="Message body markdown/text")
    citations = models.JSONField(default=list, blank=True, help_text="List of source citations with document, page, snippet")
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"[{self.sender}] {self.content[:40]}..."


class ChatHistory(models.Model):
    """
    Legacy Q&A table retained for backward compatibility with existing views.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chats')
    company = models.ForeignKey(Company, on_delete=models.SET_NULL, null=True, blank=True, related_name='chats')
    question = models.TextField(help_text="User prompt or question")
    answer = models.TextField(help_text="AI Sales Copilot generated response")
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']
        verbose_name_plural = "Chat Histories"

    def __str__(self):
        return f"Chat with {self.user.username} at {self.timestamp.strftime('%Y-%m-%d %H:%M')}"
