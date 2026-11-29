from rest_framework import serializers
from .models import UploadedDocument

class UploadedDocumentSerializer(serializers.ModelSerializer):
    human_file_size = serializers.ReadOnlyField()

    class Meta:
        model = UploadedDocument
        fields = [
            'id', 'title', 'file', 'file_name', 'file_type', 'file_size',
            'human_file_size', 'page_count', 'chunk_count', 'status',
            'error_message', 'summary', 'category', 'uploaded_at', 'updated_at'
        ]
        read_only_fields = ['id', 'file_name', 'file_type', 'file_size', 'chunk_count', 'page_count', 'status', 'error_message', 'uploaded_at', 'updated_at']
