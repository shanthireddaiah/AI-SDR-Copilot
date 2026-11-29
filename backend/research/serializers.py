from rest_framework import serializers
from .models import Company, ResearchReport

class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = [
            'id', 'name', 'website', 'industry', 'user_description',
            'overview', 'products', 'business_model', 'target_customers',
            'competitors', 'challenges', 'pain_points', 'sales_opportunities',
            'sales_insights', 'sources_used', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'overview', 'products', 'business_model', 'target_customers',
            'competitors', 'challenges', 'pain_points', 'sales_opportunities',
            'sales_insights', 'sources_used', 'created_at', 'updated_at'
        ]


class ResearchReportSerializer(serializers.ModelSerializer):
    company_name = serializers.SerializerMethodField()
    document_title = serializers.SerializerMethodField()

    class Meta:
        model = ResearchReport
        fields = [
            'id', 'user', 'company', 'company_name', 'document', 'document_title',
            'title', 'report_type', 'executive_summary', 'content', 'sources', 'created_at'
        ]
        read_only_fields = ['id', 'user', 'created_at']

    def get_company_name(self, obj):
        return obj.company.name if obj.company else None

    def get_document_title(self, obj):
        return obj.document.title if obj.document else None
