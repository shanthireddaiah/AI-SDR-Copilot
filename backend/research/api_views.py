import logging
from django.http import HttpResponse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions

from .models import Company, ResearchReport
from .serializers import CompanySerializer, ResearchReportSerializer
from .services import generate_company_research, generate_research_pdf_report
from rag.models import UploadedDocument
from rag.services import generate_rag_answer

logger = logging.getLogger(__name__)


class CompanyListCreateAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        companies = Company.objects.filter(user=request.user)
        search = request.GET.get('search', '').strip()
        industry = request.GET.get('industry', '').strip()

        if search:
            companies = companies.filter(name__icontains=search)
        if industry:
            companies = companies.filter(industry__icontains=industry)

        serializer = CompanySerializer(companies, many=True)
        return Response({
            'count': companies.count(),
            'companies': serializer.data
        })

    def post(self, request):
        name = request.data.get('name', '').strip()
        website = request.data.get('website', '').strip()
        industry = request.data.get('industry', '').strip()
        user_description = request.data.get('user_description', '').strip()

        if not name:
            return Response({'error': 'Company name is required.'}, status=status.HTTP_400_BAD_REQUEST)

        # Generate multi-dimension enterprise research
        research_data = generate_company_research(
            name=name,
            website=website,
            industry=industry,
            description=user_description,
            user_id=request.user.id
        )

        company = Company.objects.create(
            user=request.user,
            name=name,
            website=website,
            industry=research_data.get('industry', industry) or 'Enterprise Technology',
            user_description=user_description,
            overview=research_data.get('overview', ''),
            products=research_data.get('products', ''),
            business_model=research_data.get('business_model', ''),
            target_customers=research_data.get('target_customers', ''),
            competitors=research_data.get('competitors', ''),
            challenges=research_data.get('challenges', ''),
            pain_points=research_data.get('pain_points', ''),
            sales_opportunities=research_data.get('sales_opportunities', ''),
            sales_insights=research_data.get('sales_insights', ''),
            sources_used=research_data.get('sources_used', [])
        )

        return Response(CompanySerializer(company).data, status=status.HTTP_201_CREATED)


class CompanyDetailAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, pk, user):
        try:
            return Company.objects.get(pk=pk, user=user)
        except Company.DoesNotExist:
            return None

    def get(self, request, pk):
        company = self.get_object(pk, request.user)
        if not company:
            return Response({'error': 'Company not found.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(CompanySerializer(company).data)

    def delete(self, request, pk):
        company = self.get_object(pk, request.user)
        if not company:
            return Response({'error': 'Company not found.'}, status=status.HTTP_404_NOT_FOUND)
        company.delete()
        return Response({'message': 'Company record deleted successfully.'})


class CompanyExportPDFAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        try:
            company = Company.objects.get(pk=pk, user=request.user)
        except Company.DoesNotExist:
            return Response({'error': 'Company not found.'}, status=status.HTTP_404_NOT_FOUND)

        research_data = {
            "overview": company.overview,
            "products": company.products,
            "industry": company.industry,
            "business_model": company.business_model,
            "target_customers": company.target_customers,
            "competitors": company.competitors,
            "challenges": company.challenges,
            "sales_opportunities": company.sales_opportunities,
            "sales_insights": company.sales_insights,
            "sources_used": company.sources_used
        }

        pdf_bytes = generate_research_pdf_report(
            company_name=company.name,
            research_data=research_data,
            report_title=f"AI SDR Enterprise Intelligence Report - {company.name}"
        )

        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        filename = f"{company.name.lower().replace(' ', '_')}_research_report.pdf"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response


class ReportListCreateAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        reports = ResearchReport.objects.filter(user=request.user)
        return Response({
            'count': reports.count(),
            'reports': ResearchReportSerializer(reports, many=True).data
        })

    def post(self, request):
        report_type = request.data.get('report_type', ResearchReport.TYPE_COMPANY)
        company_id = request.data.get('company_id')
        document_id = request.data.get('document_id')
        custom_title = request.data.get('title', '').strip()

        company = None
        doc = None
        title = custom_title
        exec_summary = ""
        content = ""
        sources = []

        if company_id:
            try:
                company = Company.objects.get(id=company_id, user=request.user)
                if not title:
                    title = f"Executive Intelligence Dossier: {company.name}"
                exec_summary = company.overview or f"Strategic B2B market intelligence dossier for {company.name}."
                content = (
                    f"# Executive Intelligence Report: {company.name}\n\n"
                    f"## 1. Business Overview\n{company.overview}\n\n"
                    f"## 2. Products & Platform Offerings\n{company.products}\n\n"
                    f"## 3. Business Model & Revenue Mechanics\n{company.business_model}\n\n"
                    f"## 4. Target Customers & Personas\n{company.target_customers}\n\n"
                    f"## 5. Competitor Landscape\n{company.competitors}\n\n"
                    f"## 6. Challenges & Friction Points\n{company.challenges}\n\n"
                    f"## 7. Strategic Sales Opportunities\n{company.sales_opportunities}\n\n"
                    f"## 8. Tactical Sales Insights\n{company.sales_insights}\n"
                )
                sources = company.sources_used
            except Company.DoesNotExist:
                return Response({'error': 'Selected company not found.'}, status=status.HTTP_404_NOT_FOUND)

        elif document_id:
            try:
                doc = UploadedDocument.objects.get(id=document_id, user=request.user)
                if not title:
                    title = f"Document Intelligence Summary: {doc.title}"
                rag_res = generate_rag_answer(
                    question="Provide a comprehensive executive summary and structured analysis of this document.",
                    user_id=request.user.id,
                    document_id=doc.id
                )
                content = rag_res.get('answer', '')
                exec_summary = doc.summary or content[:250] + '...'
                sources = rag_res.get('citations', [])
            except UploadedDocument.DoesNotExist:
                return Response({'error': 'Selected document not found.'}, status=status.HTTP_404_NOT_FOUND)
        else:
            return Response({'error': 'Please provide either company_id or document_id.'}, status=status.HTTP_400_BAD_REQUEST)

        report = ResearchReport.objects.create(
            user=request.user,
            company=company,
            document=doc,
            title=title,
            report_type=report_type,
            executive_summary=exec_summary,
            content=content,
            sources=sources
        )

        return Response(ResearchReportSerializer(report).data, status=status.HTTP_201_CREATED)


class ReportDetailAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, pk, user):
        try:
            return ResearchReport.objects.get(pk=pk, user=user)
        except ResearchReport.DoesNotExist:
            return None

    def get(self, request, pk):
        report = self.get_object(pk, request.user)
        if not report:
            return Response({'error': 'Report not found.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(ResearchReportSerializer(report).data)

    def delete(self, request, pk):
        report = self.get_object(pk, request.user)
        if not report:
            return Response({'error': 'Report not found.'}, status=status.HTTP_404_NOT_FOUND)
        report.delete()
        return Response({'message': 'Report deleted successfully.'})


class ReportDownloadPDFAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        try:
            report = ResearchReport.objects.get(pk=pk, user=request.user)
        except ResearchReport.DoesNotExist:
            return Response({'error': 'Report not found.'}, status=status.HTTP_404_NOT_FOUND)

        company_name = report.company.name if report.company else (report.document.title if report.document else "Intelligence Dossier")
        research_data = {
            "overview": report.executive_summary,
            "products": report.content,
            "sources_used": report.sources
        }

        pdf_bytes = generate_research_pdf_report(
            company_name=company_name,
            research_data=research_data,
            report_title=report.title
        )

        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        filename = f"{report.title.lower().replace(' ', '_')[:35]}.pdf"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response
