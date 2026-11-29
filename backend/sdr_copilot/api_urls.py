from django.urls import path
from accounts.api_views import LoginAPIView, RegisterAPIView, CurrentUserAPIView, LogoutAPIView
from dashboard.api_views import DashboardStatsAPIView
from rag.api_views import DocumentListCreateAPIView, DocumentDetailAPIView, DocumentReindexAPIView, DirectRAGQueryAPIView
from chat.api_views import ConversationListCreateAPIView, ConversationDetailAPIView, ConversationMessagesAPIView
from research.api_views import CompanyListCreateAPIView, CompanyDetailAPIView, CompanyExportPDFAPIView, ReportListCreateAPIView, ReportDetailAPIView, ReportDownloadPDFAPIView
from outreach.api_views import OutreachListAPIView, OutreachGenerateAPIView, OutreachDetailAPIView, OutreachExportAPIView
from settings.api_views import UserProfileAPIView

app_name = 'api'

urlpatterns = [
    # Auth Endpoints
    path('auth/login/', LoginAPIView.as_view(), name='api_login'),
    path('auth/register/', RegisterAPIView.as_view(), name='api_register'),
    path('auth/me/', CurrentUserAPIView.as_view(), name='api_current_user'),
    path('auth/logout/', LogoutAPIView.as_view(), name='api_logout'),

    # Dashboard
    path('dashboard/stats/', DashboardStatsAPIView.as_view(), name='api_dashboard_stats'),

    # Document Management & RAG
    path('documents/', DocumentListCreateAPIView.as_view(), name='api_documents_list_create'),
    path('documents/<int:pk>/', DocumentDetailAPIView.as_view(), name='api_document_detail'),
    path('documents/<int:pk>/reindex/', DocumentReindexAPIView.as_view(), name='api_document_reindex'),
    path('documents/query/', DirectRAGQueryAPIView.as_view(), name='api_document_query'),

    # AI Research Chat
    path('chat/conversations/', ConversationListCreateAPIView.as_view(), name='api_conversations_list_create'),
    path('chat/conversations/<int:pk>/', ConversationDetailAPIView.as_view(), name='api_conversation_detail'),
    path('chat/conversations/<int:pk>/messages/', ConversationMessagesAPIView.as_view(), name='api_conversation_messages'),

    # Company Research
    path('research/companies/', CompanyListCreateAPIView.as_view(), name='api_companies_list_create'),
    path('research/companies/<int:pk>/', CompanyDetailAPIView.as_view(), name='api_company_detail'),
    path('research/companies/<int:pk>/export-pdf/', CompanyExportPDFAPIView.as_view(), name='api_company_export_pdf'),

    # Research Reports
    path('reports/', ReportListCreateAPIView.as_view(), name='api_reports_list_create'),
    path('reports/<int:pk>/', ReportDetailAPIView.as_view(), name='api_report_detail'),
    path('reports/<int:pk>/download/', ReportDownloadPDFAPIView.as_view(), name='api_report_download_pdf'),

    # AI Outreach Campaigns
    path('outreach/messages/', OutreachListAPIView.as_view(), name='api_outreach_list'),
    path('outreach/generate/', OutreachGenerateAPIView.as_view(), name='api_outreach_generate'),
    path('outreach/messages/<int:pk>/', OutreachDetailAPIView.as_view(), name='api_outreach_detail'),
    path('outreach/messages/<int:pk>/export/', OutreachExportAPIView.as_view(), name='api_outreach_export'),

    # User Profile & Settings
    path('settings/profile/', UserProfileAPIView.as_view(), name='api_profile'),
]
