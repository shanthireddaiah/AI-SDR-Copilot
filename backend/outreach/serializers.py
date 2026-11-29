from rest_framework import serializers
from .models import OutreachMessage

class OutreachMessageSerializer(serializers.ModelSerializer):
    company_name = serializers.SerializerMethodField()
    message_type_display = serializers.CharField(source='get_message_type_display', read_only=True)

    class Meta:
        model = OutreachMessage
        fields = [
            'id', 'user', 'company', 'company_name', 'message_type',
            'message_type_display', 'target_role', 'subject', 'content',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']

    def get_company_name(self, obj):
        return obj.company.name if obj.company else "General Prospect"
