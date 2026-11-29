from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status
from .models import UserProfile
from accounts.serializers import UserSerializer

class UserProfileAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        return Response({
            'user': UserSerializer(request.user).data,
            'job_title': profile.job_title,
            'target_industry': profile.target_industry,
            'preferred_tone': profile.preferred_tone,
            'custom_openai_key_configured': bool(profile.custom_openai_key and profile.custom_openai_key.startswith('sk-')),
            'custom_openai_key_masked': f"{profile.custom_openai_key[:6]}...{profile.custom_openai_key[-4:]}" if profile.custom_openai_key and len(profile.custom_openai_key) > 10 else ''
        })

    def put(self, request):
        profile, _ = UserProfile.objects.get_or_create(user=request.user)

        job_title = request.data.get('job_title')
        target_industry = request.data.get('target_industry')
        preferred_tone = request.data.get('preferred_tone')
        custom_openai_key = request.data.get('custom_openai_key')

        if job_title is not None:
            profile.job_title = job_title.strip()
        if target_industry is not None:
            profile.target_industry = target_industry.strip()
        if preferred_tone is not None:
            profile.preferred_tone = preferred_tone.strip()
        if custom_openai_key is not None:
            # If user sent empty string, clear it; otherwise update
            profile.custom_openai_key = custom_openai_key.strip()

        profile.save()

        # Update user first/last name/email if provided
        first_name = request.data.get('first_name')
        last_name = request.data.get('last_name')
        email = request.data.get('email')

        user = request.user
        updated_user = False
        if first_name is not None:
            user.first_name = first_name.strip()
            updated_user = True
        if last_name is not None:
            user.last_name = last_name.strip()
            updated_user = True
        if email is not None and email.strip():
            user.email = email.strip().lower()
            updated_user = True

        if updated_user:
            user.save()

        return Response({
            'message': 'Profile updated successfully.',
            'user': UserSerializer(user).data,
            'job_title': profile.job_title,
            'target_industry': profile.target_industry,
            'preferred_tone': profile.preferred_tone,
            'custom_openai_key_configured': bool(profile.custom_openai_key and profile.custom_openai_key.startswith('sk-'))
        })
