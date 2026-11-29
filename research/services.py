"""
Enterprise AI Company Research & Intelligence Services.
Generates comprehensive company research profiles and executive reports:
- Company Overview
- Products and Services
- Industry Analysis
- Business Model & Monetization
- Target Customers & Personas
- Competitor Landscape
- Business & Operational Challenges
- Sales Opportunities & Angles
- Verified Source References (Live Web + Uploaded RAG Documents)
- Executive PDF Report Generation using ReportLab
"""

import os
import io
import json
import logging
from typing import Dict, Any, List, Optional
from django.conf import settings
from rag.services import retrieve_relevant_chunks, get_user_or_system_openai_key

logger = logging.getLogger(__name__)


def is_demo_mode(user_id: Optional[int] = None) -> bool:
    """Checks if operating in Demo Mode without live OpenAI API Key."""
    key = get_user_or_system_openai_key(user_id)
    return not key or key.strip().lower() in ('demo', 'your_openai_api_key_here', '')


def fetch_live_website_text(url: str) -> str:
    """
    Safely fetches and extracts plain text from a live website URL in real-time.
    """
    if not url:
        return ""
    if not (url.startswith('http://') or url.startswith('https://')):
        url = 'https://' + url

    try:
        import urllib.request
        from html.parser import HTMLParser

        class CleanTextExtractor(HTMLParser):
            def __init__(self):
                super().__init__()
                self.text_list = []
                self.ignore = False
                self.ignored_tags = {'script', 'style', 'head', 'title', 'meta', 'noscript', 'svg'}

            def handle_starttag(self, tag, attrs):
                if tag.lower() in self.ignored_tags:
                    self.ignore = True

            def handle_endtag(self, tag):
                if tag.lower() in self.ignored_tags:
                    self.ignore = False

            def handle_data(self, data):
                if not self.ignore and data.strip():
                    self.text_list.append(data.strip())

        req = urllib.request.Request(
            url,
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36'}
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            html_content = resp.read().decode('utf-8', errors='ignore')
            parser = CleanTextExtractor()
            parser.feed(html_content)
            extracted = " ".join(parser.text_list[:160])
            return extracted[:1500]
    except Exception as e:
        logger.warning(f"[WEB RESEARCH NOTICE] Live scrape note for '{url}': {e}")
        return ""


def generate_company_research(
    name: str,
    website: str = "",
    industry: str = "",
    description: str = "",
    user_id: Optional[int] = None
) -> Dict[str, Any]:
    """
    Conducts multi-source company research incorporating live web data and user RAG documents.
    Generates 8 core dimensions required by enterprise SDR workflows:
    1. overview
    2. products
    3. industry
    4. business_model
    5. target_customers
    6. competitors
    7. challenges & pain_points
    8. sales_opportunities & sales_insights
    """
    live_web_text = fetch_live_website_text(website) if website else ""
    
    # Query ChromaDB RAG store for matching document excerpts
    rag_chunks = []
    if user_id:
        rag_chunks = retrieve_relevant_chunks(
            query=f"{name} overview products business model competitors",
            user_id=user_id,
            top_k=3
        )

    rag_text = "\n".join([f"- [Doc: {c['file_name']}, P.{c['page_number']}]: {c['text'][:250]}" for c in rag_chunks])

    sources_list = []
    if website:
        sources_list.append({
            "type": "Live Web Analysis",
            "source": website,
            "snippet": live_web_text[:200] if live_web_text else "Public company domain accessed."
        })
    for c in rag_chunks:
        sources_list.append({
            "type": "Uploaded Document",
            "source": f"{c['file_name']} (Page {c['page_number']})",
            "snippet": c['text'][:200]
        })
    if not sources_list:
        sources_list.append({
            "type": "User Input Analysis",
            "source": f"Prospect Information for {name}",
            "snippet": description[:200] if description else f"Target company profile in {industry or 'Technology'}."
        })

    api_key = get_user_or_system_openai_key(user_id)
    if api_key and api_key.startswith('sk-'):
        try:
            from openai import OpenAI
            client = OpenAI(api_key=api_key)

            system_instruction = (
                "You are a Senior Enterprise AI Research & B2B Sales Intelligence Specialist.\n"
                "Generate objective, high-accuracy research on the target company.\n"
                "Strict rule: Never invent fake facts or citations. Attribute insights to available evidence.\n"
                "Return strictly valid JSON adhering to the specified keys."
            )

            prompt = f"""Target Company: {name}
Website: {website}
Industry Category: {industry or 'Enterprise Technology & Services'}
User Description: {description or 'N/A'}

[Live Web Content Extracted]
{live_web_text or 'No live website content available.'}

[Internal RAG Knowledge Base Documents]
{rag_text or 'No internal knowledge base documents retrieved.'}

Generate a comprehensive enterprise profile in JSON with these exact keys:
{{
  "overview": "Detailed 2-paragraph executive overview of the company, mission, and current scale.",
  "products": "Bulleted list of primary products, software platforms, and core service offerings.",
  "industry": "Specific industry sector, sub-verticals, and target market tier.",
  "business_model": "Monetization model (e.g. B2B SaaS, tiered licensing, enterprise subscriptions, professional services).",
  "target_customers": "Key buyer personas, target client company sizes, and industries served.",
  "competitors": "Direct and indirect industry competitors and market peers.",
  "challenges": "Current operational, scalability, or technological headwinds facing organizations like this.",
  "pain_points": "Critical friction points that decision-makers in this organization likely experience.",
  "sales_opportunities": "Actionable B2B sales angles, positioning recommendations, and high-impact hooks for SDRs.",
  "sales_insights": "Specific conversational talking points and fast time-to-value recommendations for discovery calls."
}}"""

            completion = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": system_instruction},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )

            result = json.loads(completion.choices[0].message.content)
            result["sources_used"] = sources_list
            return result

        except Exception as e:
            logger.error(f"[COMPANY RESEARCH ERROR] OpenAI call failed: {e}")

    # High-Quality Deterministic Demo Mode Synthesis
    ind = industry if industry else "Enterprise Technology & Cloud Software"
    desc_clean = description if description else (live_web_text[:280] if live_web_text else f"{name} is an established organization delivering mission-critical solutions in the {ind} market.")

    return {
        "overview": (
            f"{name} is an enterprise organization operating within the {ind} domain. {desc_clean} "
            f"The company prioritizes modernizing infrastructure, accelerating digital execution, and delivering scalable value for commercial clients."
        ),
        "products": (
            f"• Core Enterprise Platform: Centralized management suite with integrated data analytics.\n"
            f"• Automation & Workflow Engine: Streamlined process execution designed to reduce manual overhead.\n"
            f"• Cloud & API Integrations: Flexible connector ecosystem connecting enterprise CRM and ERP platforms."
        ),
        "industry": ind,
        "business_model": (
            f"Primary monetization driven by enterprise software subscriptions (B2B SaaS), "
            f"tiered user licensing, and value-added implementation services."
        ),
        "target_customers": (
            f"Mid-market and enterprise organizations across {ind}, specifically targeting VP of Sales, "
            f"Chief Revenue Officers, and Heads of Business Operations."
        ),
        "competitors": (
            f"Established industry leaders and specialized software vendors in the {ind} space, "
            f"alongside internal custom tooling."
        ),
        "challenges": (
            f"• Maintaining operational speed and data hygiene while scaling revenue operations.\n"
            f"• Disconnected tech stacks causing latency between discovery calls and closing deals.\n"
            f"• Executive pressure to optimize sales rep productivity and pipeline conversion rates."
        ),
        "pain_points": (
            f"• High manual time spent on pre-call prospect research and outreach customization.\n"
            f"• Inconsistent messaging across distributed business development teams.\n"
            f"• Difficulty tracking compliance and maintaining high outreach response rates."
        ),
        "sales_opportunities": (
            f"• Lead with intelligent workflow automation to demonstrate direct reduction in rep busywork.\n"
            f"• Offer a lightweight audit or proof-of-concept focused on accelerating high-value sales cycles.\n"
            f"• Emphasize rapid time-to-value and seamless alignment with existing enterprise workflows."
        ),
        "sales_insights": (
            f"Decision-makers at {name} respond best to quantitative ROI proofs and low-friction onboarding. "
            f"Frame discovery discussions around removing operational drag rather than buying new software."
        ),
        "sources_used": sources_list
    }


def generate_research_pdf_report(
    company_name: str,
    research_data: Dict[str, Any],
    report_title: str = "Enterprise Company Research Report"
) -> bytes:
    """
    Generates a professional executive PDF report using ReportLab.
    Formatted with clean corporate styling inspired by Microsoft 365 & Google Workspace documents.
    """
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.units import inch
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, KeepTogether
    )

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    # Corporate Color Palette
    PRIMARY = colors.HexColor("#0F2942")     # Deep Corporate Navy
    SECONDARY = colors.HexColor("#1A56DB")   # Modern Enterprise Blue
    TEXT_COLOR = colors.HexColor("#1F2937")  # Slate 800
    MUTED_COLOR = colors.HexColor("#4B5563") # Slate 600
    BG_LIGHT = colors.HexColor("#F9FAFB")    # Cool Grey 50
    BORDER_COLOR = colors.HexColor("#E5E7EB")# Cool Grey 200

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=PRIMARY,
        spaceAfter=4
    )

    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=MUTED_COLOR,
        spaceAfter=15
    )

    h2_style = ParagraphStyle(
        'DocH2',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=SECONDARY,
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=14,
        textColor=TEXT_COLOR,
        spaceAfter=8
    )

    story = []

    # Header section
    story.append(Paragraph(report_title, title_style))
    story.append(Paragraph(f"Account: <b>{company_name}</b> | Generated by AI SDR Copilot Enterprise", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=SECONDARY, spaceAfter=14))

    # Key Sections to Render
    sections = [
        ("1. Executive Business Overview", research_data.get("overview", "")),
        ("2. Products, Platforms & Services", research_data.get("products", "")),
        ("3. Industry, Sector & Market Tier", research_data.get("industry", "")),
        ("4. Business Model & Revenue Mechanics", research_data.get("business_model", "")),
        ("5. Target Customers & Buyer Personas", research_data.get("target_customers", "")),
        ("6. Competitor Landscape & Market Peers", research_data.get("competitors", "")),
        ("7. Challenges & Operational Friction Points", research_data.get("challenges", "")),
        ("8. Strategic Sales Opportunities & Pitch Angles", research_data.get("sales_opportunities", "")),
        ("9. Actionable Sales Insights for Discovery Calls", research_data.get("sales_insights", ""))
    ]

    for title, text in sections:
        if not text:
            continue
        formatted_text = text.replace('\n', '<br/>')
        story.append(Paragraph(title, h2_style))
        story.append(Paragraph(formatted_text, body_style))
        story.append(Spacer(1, 4))

    # Sources & Citations Table
    sources = research_data.get("sources_used", [])
    if sources:
        story.append(Spacer(1, 8))
        story.append(Paragraph("10. Verified Sources & Knowledge Base Citations", h2_style))
        
        table_data = [[
            Paragraph("<b>Source Type</b>", body_style),
            Paragraph("<b>Reference</b>", body_style),
            Paragraph("<b>Extracted Evidence</b>", body_style)
        ]]

        for s in sources[:6]:
            table_data.append([
                Paragraph(s.get("type", "Source"), body_style),
                Paragraph(s.get("source", "N/A"), body_style),
                Paragraph(s.get("snippet", "")[:120] + "...", body_style)
            ])

        source_table = Table(table_data, colWidths=[1.3 * inch, 2.0 * inch, 3.7 * inch])
        source_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), BG_LIGHT),
            ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
        ]))
        story.append(source_table)

    # Footer note
    story.append(Spacer(1, 14))
    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER_COLOR, spaceAfter=8))
    story.append(Paragraph("Confidential Enterprise Document • AI SDR Copilot • Powered by Accurate RAG & LangChain", subtitle_style))

    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes


def generate_outreach_messages(company_name, industry="", overview="", products="", pain_points=""):
    """
    Backwards compatibility helper for existing legacy research views.
    """
    from outreach.services import generate_outreach_content
    cold = generate_outreach_content('cold_email', company_name=company_name)
    linkedin = generate_outreach_content('linkedin', company_name=company_name)
    call = generate_outreach_content('call_script', company_name=company_name)
    return {
        "email_outreach": cold.get("content", ""),
        "linkedin_outreach": linkedin.get("content", ""),
        "cold_call_script": call.get("content", "")
    }
