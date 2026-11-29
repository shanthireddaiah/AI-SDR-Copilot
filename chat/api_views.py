import logging
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions

from .models import ChatConversation, ChatMessage
from .serializers import ChatConversationSerializer, ChatMessageSerializer
from .graph import run_sales_copilot_workflow
from research.models import Company

logger = logging.getLogger(__name__)

class ConversationListCreateAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        conversations = ChatConversation.objects.filter(user=request.user)
        serializer = ChatConversationSerializer(conversations, many=True)
        return Response({
            'count': conversations.count(),
            'conversations': serializer.data
        })

    def post(self, request):
        title = request.data.get('title', '').strip()
        company_id = request.data.get('company_id')

        company = None
        if company_id:
            try:
                company = Company.objects.get(id=company_id, user=request.user)
            except Company.DoesNotExist:
                pass

        if not title:
            title = f"Research on {company.name}" if company else "New AI Research Chat"

        conv = ChatConversation.objects.create(
            user=request.user,
            company=company,
            title=title
        )
        return Response(ChatConversationSerializer(conv).data, status=status.HTTP_201_CREATED)


class ConversationDetailAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, pk, user):
        try:
            return ChatConversation.objects.get(pk=pk, user=user)
        except ChatConversation.DoesNotExist:
            return None

    def get(self, request, pk):
        conv = self.get_object(pk, request.user)
        if not conv:
            return Response({'error': 'Conversation not found.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(ChatConversationSerializer(conv).data)

    def delete(self, request, pk):
        conv = self.get_object(pk, request.user)
        if not conv:
            return Response({'error': 'Conversation not found.'}, status=status.HTTP_404_NOT_FOUND)
        conv.delete()
        return Response({'message': 'Conversation deleted successfully.'})


class ConversationMessagesAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        try:
            conv = ChatConversation.objects.get(pk=pk, user=request.user)
        except ChatConversation.DoesNotExist:
            return Response({'error': 'Conversation not found.'}, status=status.HTTP_404_NOT_FOUND)

        messages = conv.messages.all()
        return Response({
            'conversation_id': conv.id,
            'title': conv.title,
            'company': {
                'id': conv.company.id,
                'name': conv.company.name
            } if conv.company else None,
            'messages': ChatMessageSerializer(messages, many=True).data
        })

    def post(self, request, pk):
        try:
            conv = ChatConversation.objects.get(pk=pk, user=request.user)
        except ChatConversation.DoesNotExist:
            return Response({'error': 'Conversation not found.'}, status=status.HTTP_404_NOT_FOUND)

        question = request.data.get('content', '').strip()
        if not question:
            return Response({'error': 'Message content is required.'}, status=status.HTTP_400_BAD_REQUEST)

        # Step 1: Save User Message
        user_msg = ChatMessage.objects.create(
            conversation=conv,
            sender=ChatMessage.SENDER_USER,
            content=question
        )

        # Step 2: Auto-update conversation title if it is the default title
        if conv.title in ('New Research Conversation', 'New AI Research Chat'):
            conv.title = question[:45] + ('...' if len(question) > 45 else '')
            conv.save(update_fields=['title'])

        # Step 3: Run LangGraph RAG Workflow
        company_id = conv.company_id
        ai_output = run_sales_copilot_workflow(
            question=question,
            user_id=request.user.id,
            company_id=company_id
        )

        answer_text = ai_output.get('response', '')
        citations = ai_output.get('citations', [])

        # Step 4: Save AI Message
        ai_msg = ChatMessage.objects.create(
            conversation=conv,
            sender=ChatMessage.SENDER_ASSISTANT,
            content=answer_text,
            citations=citations
        )

        conv.save()  # update updated_at timestamp

        return Response({
            'user_message': ChatMessageSerializer(user_msg).data,
            'assistant_message': ChatMessageSerializer(ai_msg).data
        }, status=status.HTTP_201_CREATED)
