import logging
from django.http import HttpResponse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions

from .models import OutreachMessage
from .serializers import OutreachMessageSerializer
from .services import generate_outreach_content, export_as_pdf, export_as_txt
from research.models import Company

logger = logging.getLogger(__name__)


class OutreachListAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        messages = OutreachMessage.objects.filter(user=request.user)
        msg_type = request.GET.get('type', '').strip()
        company_id = request.GET.get('company_id')

        if msg_type:
            messages = messages.filter(message_type=msg_type)
        if company_id:
            messages = messages.filter(company_id=company_id)

        serializer = OutreachMessageSerializer(messages, many=True)
        return Response({
            'count': messages.count(),
            'messages': serializer.data
        })


class OutreachGenerateAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        message_type = request.data.get('message_type', OutreachMessage.TYPE_COLD_EMAIL)
        company_id = request.data.get('company_id')
        company_name = request.data.get('company_name', '').strip()
        target_role = request.data.get('target_role', 'Decision Maker / VP of Sales').strip()
        tone = request.data.get('tone', 'Professional & Consultative').strip()

        company = None
        if company_id:
            try:
                company = Company.objects.get(id=company_id, user=request.user)
                company_name = company.name
            except Company.DoesNotExist:
                pass

        if not company_name and not company:
            company_name = "Target Enterprise Prospect"

        gen_result = generate_outreach_content(
            message_type=message_type,
            company=company,
            target_role=target_role,
            company_name=company_name,
            tone=tone,
            user_id=request.user.id
        )

        subject = gen_result.get('subject', f"Connecting with {company_name}")
        content = gen_result.get('content', '')

        # Auto-save campaign record
        outreach = OutreachMessage.objects.create(
            user=request.user,
            company=company,
            message_type=message_type,
            target_role=target_role,
            subject=subject,
            content=content
        )

        return Response({
            'message': 'Outreach campaign generated successfully!',
            'data': OutreachMessageSerializer(outreach).data
        }, status=status.HTTP_201_CREATED)


class OutreachDetailAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, pk, user):
        try:
            return OutreachMessage.objects.get(pk=pk, user=user)
        except OutreachMessage.DoesNotExist:
            return None

    def get(self, request, pk):
        outreach = self.get_object(pk, request.user)
        if not outreach:
            return Response({'error': 'Message not found.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(OutreachMessageSerializer(outreach).data)

    def put(self, request, pk):
        outreach = self.get_object(pk, request.user)
        if not outreach:
            return Response({'error': 'Message not found.'}, status=status.HTTP_404_NOT_FOUND)

        subject = request.data.get('subject', outreach.subject)
        content = request.data.get('content', outreach.content)
        target_role = request.data.get('target_role', outreach.target_role)

        outreach.subject = subject
        outreach.content = content
        outreach.target_role = target_role
        outreach.save()

        return Response({
            'message': 'Outreach message updated successfully.',
            'data': OutreachMessageSerializer(outreach).data
        })

    def delete(self, request, pk):
        outreach = self.get_object(pk, request.user)
        if not outreach:
            return Response({'error': 'Message not found.'}, status=status.HTTP_404_NOT_FOUND)
        outreach.delete()
        return Response({'message': 'Outreach campaign deleted.'})


class OutreachExportAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        try:
            outreach = OutreachMessage.objects.get(pk=pk, user=request.user)
        except OutreachMessage.DoesNotExist:
            return Response({'error': 'Message not found.'}, status=status.HTTP_404_NOT_FOUND)

        fmt = request.GET.get('format', 'pdf').lower()
        title = f"{outreach.get_message_type_display()} - {outreach.subject}"

        if fmt == 'txt':
            txt_bytes = export_as_txt(title, outreach.content)
            response = HttpResponse(txt_bytes, content_type='text/plain')
            response['Content-Disposition'] = f'attachment; filename="outreach_{outreach.id}.txt"'
            return response
        else:
            pdf_bytes = export_as_pdf(title, outreach.content)
            response = HttpResponse(pdf_bytes, content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="outreach_{outreach.id}.pdf"'
            return response
