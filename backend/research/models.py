from django.db import models
from django.contrib.auth.models import User
from rag.models import UploadedDocument

class Company(models.Model):
    """
    Stores target company information submitted by users and the AI-generated research summary.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='companies', db_index=True)
    
    # Manual User Inputs
    name = models.CharField(max_length=255, db_index=True, help_text="Target Company Name")
    website = models.URLField(max_length=500, blank=True, null=True, help_text="Company Website URL")
    industry = models.CharField(max_length=255, blank=True, null=True, db_index=True, help_text="Industry Category")
    user_description = models.TextField(blank=True, null=True, help_text="User provided business description")

    # Enterprise AI Research Output
    overview = models.TextField(blank=True, null=True, help_text="AI Business Overview")
    products = models.TextField(blank=True, null=True, help_text="AI Extracted Products & Services")
    business_model = models.TextField(blank=True, null=True, help_text="Business Model & Revenue Streams")
    target_customers = models.TextField(blank=True, null=True, help_text="Target Customers & Personas")
    competitors = models.TextField(blank=True, null=True, help_text="Key Competitors & Market Landscape")
    challenges = models.TextField(blank=True, null=True, help_text="Business & Operational Challenges")
    pain_points = models.TextField(blank=True, null=True, help_text="Possible Customer Pain Points")
    sales_opportunities = models.TextField(blank=True, null=True, help_text="Sales Opportunities & Angles")
    sales_insights = models.TextField(blank=True, null=True, help_text="AI Generated Sales Insights")
    sources_used = models.JSONField(default=list, blank=True, help_text="Source references (documents or public sources)")

    # AI-Generated Outreach Messages (Legacy / Quick Cache)
    email_outreach = models.TextField(blank=True, null=True, help_text="Personalized Email Draft")
    linkedin_outreach = models.TextField(blank=True, null=True, help_text="LinkedIn Direct Message Draft")
    cold_call_script = models.TextField(blank=True, null=True, help_text="Cold Outreach Call Pitch")

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "Companies"

    def __str__(self):
        return self.name


class ResearchReport(models.Model):
    """
    Stores generated executive research and document intelligence reports.
    Downloadable as PDF.
    """
    TYPE_COMPANY = 'company_research'
    TYPE_DOCUMENT = 'document_summary'
    TYPE_CHOICES = [
        (TYPE_COMPANY, 'Company Intelligence Report'),
        (TYPE_DOCUMENT, 'Document Executive Summary'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='research_reports')
    company = models.ForeignKey(Company, on_delete=models.SET_NULL, null=True, blank=True, related_name='reports')
    document = models.ForeignKey(UploadedDocument, on_delete=models.SET_NULL, null=True, blank=True, related_name='reports')
    title = models.CharField(max_length=255, help_text="Report Title")
    report_type = models.CharField(max_length=50, choices=TYPE_CHOICES, default=TYPE_COMPANY)
    executive_summary = models.TextField(blank=True, default='')
    content = models.TextField(help_text="Full structured report markdown/text")
    sources = models.JSONField(default=list, blank=True, help_text="Citations and sources consulted")
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.get_report_type_display()})"
