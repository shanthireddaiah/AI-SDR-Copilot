from rest_framework import serializers
from django.contrib.auth.models import User
from settings.models import UserProfile

class UserSerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()
    job_title = serializers.SerializerMethodField()
    target_industry = serializers.SerializerMethodField()
    preferred_tone = serializers.SerializerMethodField()
    has_custom_openai_key = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'role', 'job_title', 'target_industry', 'preferred_tone', 'has_custom_openai_key', 'is_superuser']

    def get_role(self, obj):
        if hasattr(obj, 'profile'):
            return obj.profile.role
        return 'user'

    def get_job_title(self, obj):
        if hasattr(obj, 'profile'):
            return obj.profile.job_title
        return 'Sales Development Representative'

    def get_target_industry(self, obj):
        if hasattr(obj, 'profile'):
            return obj.profile.target_industry
        return 'Software & SaaS'

    def get_preferred_tone(self, obj):
        if hasattr(obj, 'profile'):
            return obj.profile.preferred_tone
        return 'Professional & Consultative'

    def get_has_custom_openai_key(self, obj):
        if hasattr(obj, 'profile') and obj.profile.custom_openai_key:
            return bool(obj.profile.custom_openai_key.startswith('sk-'))
        return False
