import os
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions
from django.conf import settings

from rag.models import UploadedDocument
from rag.serializers import UploadedDocumentSerializer
from rag.services import get_user_collection, is_demo_mode
from research.models import Company, ResearchReport
from research.serializers import CompanySerializer, ResearchReportSerializer
from chat.models import ChatConversation
from chat.serializers import ChatConversationSerializer
from outreach.models import OutreachMessage
from outreach.serializers import OutreachMessageSerializer


class DashboardStatsAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user

        # Actual Database Statistics
        total_docs = UploadedDocument.objects.filter(user=user).count()
        indexed_docs = UploadedDocument.objects.filter(user=user, status=UploadedDocument.STATUS_INDEXED).count()
        processing_docs = UploadedDocument.objects.filter(user=user, status=UploadedDocument.STATUS_PROCESSING).count()
        failed_docs = UploadedDocument.objects.filter(user=user, status=UploadedDocument.STATUS_FAILED).count()

        total_companies = Company.objects.filter(user=user).count()
        total_reports = ResearchReport.objects.filter(user=user).count()
        total_outreach = OutreachMessage.objects.filter(user=user).count()
        total_chats = ChatConversation.objects.filter(user=user).count()

        # ChromaDB Vector Store Count for User
        try:
            user_collection = get_user_collection(user.id)
            vector_count = user_collection.count()
        except Exception:
            vector_count = 0

        # Recent activities
        recent_documents = UploadedDocument.objects.filter(user=user).order_by('-uploaded_at')[:5]
        recent_companies = Company.objects.filter(user=user).order_by('-created_at')[:5]
        recent_chats = ChatConversation.objects.filter(user=user).order_by('-updated_at')[:5]
        recent_outreach = OutreachMessage.objects.filter(user=user).order_by('-created_at')[:5]

        # Activity timeline items
        activities = []
        for d in recent_documents:
            activities.append({
                'id': f"doc_{d.id}",
                'type': 'document',
                'action': f"Uploaded and indexed '{d.file_name}'",
                'status': d.status,
                'timestamp': d.uploaded_at
            })
        for c in recent_companies:
            activities.append({
                'id': f"comp_{c.id}",
                'type': 'company',
                'action': f"Generated research for '{c.name}'",
                'status': 'completed',
                'timestamp': c.created_at
            })
        for o in recent_outreach:
            activities.append({
                'id': f"out_{o.id}",
                'type': 'outreach',
                'action': f"Created {o.get_message_type_display()} for '{o.company.name if o.company else 'Prospect'}'",
                'status': 'ready',
                'timestamp': o.created_at
            })

        # Sort activities by timestamp desc
        activities.sort(key=lambda x: x['timestamp'], reverse=True)

        demo_active = is_demo_mode(user.id)

        return Response({
            'metrics': {
                'total_documents': total_docs,
                'indexed_documents': indexed_docs,
                'processing_documents': processing_docs,
                'failed_documents': failed_docs,
                'total_companies': total_companies,
                'total_reports': total_reports,
                'total_outreach': total_outreach,
                'total_conversations': total_chats,
                'vector_chunks_stored': vector_count
            },
            'system_status': {
                'demo_mode': demo_active,
                'ai_provider': 'OpenAI GPT-4o-mini & Embeddings' if not demo_active else 'Built-in Offline Intelligence (Demo Mode)',
                'vector_database': 'ChromaDB (Persistent)',
                'database_engine': 'MySQL 8.0'
            },
            'recent_documents': UploadedDocumentSerializer(recent_documents, many=True).data,
            'recent_companies': CompanySerializer(recent_companies, many=True).data,
            'recent_conversations': ChatConversationSerializer(recent_chats, many=True).data,
            'recent_outreach': OutreachMessageSerializer(recent_outreach, many=True).data,
            'activities': activities[:10]
        })
