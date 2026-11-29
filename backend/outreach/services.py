"""
Enterprise Sales Outreach Generation Engine & Export Service.
Generates personalized, high-converting B2B outreach across multiple formats:
- First-Contact Cold Emails
- Follow-up Sequence Emails
- Sales Value Propositions
- LinkedIn Direct InMail Messages
- Phone Cold Call Pitches
- Executive Meeting Requests
Incorporates Company Research context and user tone preferences.
Exports to PDF (ReportLab) and plain text.
"""

import os
import logging
from io import BytesIO
from typing import Dict, Any, Optional

from django.conf import settings
from rag.services import get_user_or_system_openai_key

logger = logging.getLogger(__name__)


def is_demo_mode(user_id: Optional[int] = None) -> bool:
    """Checks if running in Demo Mode without live OpenAI key."""
    key = get_user_or_system_openai_key(user_id)
    return not key or key.strip().lower() in ('demo', 'your_openai_api_key_here', '')


def generate_outreach_content(
    message_type: str,
    company: Optional[Any] = None,
    target_role: str = "Decision Maker / VP of Sales",
    company_name: str = "Target Prospect",
    tone: str = "Professional & Consultative",
    user_id: Optional[int] = None
) -> Dict[str, str]:
    """
    Generates personalized, high-converting outreach content using company research context.
    Uses OpenAI GPT-4o-mini when configured, with high-quality dynamic Demo Mode fallback.
    """
    comp_name = company.name if company else company_name
    comp_industry = company.industry if (company and company.industry) else "Enterprise Technology"
    comp_pain = company.pain_points if (company and company.pain_points) else "reducing manual operational overhead and scaling customer acquisition"
    comp_overview = company.overview if (company and company.overview) else "Leading provider of commercial solutions."
    comp_products = company.products if (company and company.products) else "Enterprise software and services"
    comp_opp = getattr(company, 'sales_opportunities', '') if company else ''

    api_key = get_user_or_system_openai_key(user_id)
    if api_key and api_key.startswith('sk-'):
        try:
            from openai import OpenAI
            client = OpenAI(api_key=api_key)

            type_descriptions = {
                'cold_email': 'a high-converting, personalized first-contact cold email with a catchy subject line',
                'follow_up': 'a courteous, value-add follow-up email referencing a previous message',
                'value_prop': 'a compelling sales value proposition memo demonstrating fast time-to-value',
                'linkedin': 'a concise, punchy LinkedIn connection note and InMail message (under 300 characters)',
                'call_script': 'a structured phone cold call script with Opener, Hook, Discovery Question, and Call To Action',
                'meeting_req': 'a formal executive meeting request for a 15-minute discovery consultation'
            }

            desc = type_descriptions.get(message_type, 'a persuasive sales outreach message')

            prompt = f"""You are an elite B2B Sales Development Representative (SDR) and Copywriter.
Generate {desc} for the prospect below.

Target Company: {comp_name}
Industry: {comp_industry}
Target Buyer Persona: {target_role}
Company Overview: {comp_overview}
Products/Services: {comp_products}
Target Pain Points: {comp_pain}
Sales Opportunities: {comp_opp}
Desired Tone: {tone}

Instructions:
1. Include a strong Subject line on line 1 formatted as 'Subject: <Your Subject>' (for email/meeting formats).
2. Keep the copy punchy, hyper-personalized, and focused on driving a 15-minute discovery call.
3. Eliminate generic sales buzzwords; reference specific account context.
"""

            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an elite B2B Sales Development Representative."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )

            raw_content = response.choices[0].message.content.strip()
            subject = f"Optimizing revenue operations for {comp_name}"

            if "Subject:" in raw_content:
                lines = raw_content.split('\n')
                for line in lines:
                    if line.strip().startswith("Subject:"):
                        subject = line.replace("Subject:", "").strip()
                        break

            return {"subject": subject, "content": raw_content}

        except Exception as e:
            logger.error(f"[OUTREACH ERROR] OpenAI generation error: {e}")

    # Rich Deterministic Demo Mode Synthesis
    return _generate_demo_outreach(message_type, comp_name, comp_industry, target_role, comp_pain)


def _generate_demo_outreach(message_type: str, comp_name: str, comp_industry: str, target_role: str, comp_pain: str) -> Dict[str, str]:
    """Generates rich, realistic outreach copy for Demo Mode."""
    if message_type == 'cold_email':
        subject = f"Quick question regarding {comp_name}'s growth initiatives"
        content = f"""Subject: {subject}

Hi {target_role},

I hope this message finds you well.

I’ve been following {comp_name}'s recent initiatives in the {comp_industry} space and was impressed by your team's market execution.

Many leaders we speak with in {comp_industry} find that {comp_pain} creates hidden latency in their sales cycles. We recently helped a peer enterprise streamline their workflows and unlock a 35% productivity boost in under 60 days.

Would you be open to a brief 10-minute discovery chat next Tuesday at 2 PM to explore if this could drive similar impact for {comp_name}?

Best regards,

[Your Name]
AI Sales Development Representative
AI SDR Copilot"""

    elif message_type == 'follow_up':
        subject = f"Re: Quick question regarding {comp_name}"
        content = f"""Subject: {subject}

Hi {target_role},

Following up on my note from last week regarding {comp_name}'s priorities for this quarter.

I know how busy things get—wanted to share a quick 2-minute insight on how organizations in {comp_industry} are directly overcoming {comp_pain} with automated sales intelligence.

Do you have 5 minutes this Thursday for a brief check-in?

Best,

[Your Name]
AI SDR Copilot"""

    elif message_type == 'value_prop':
        subject = f"Value Proposition: Accelerating Revenue Operations for {comp_name}"
        content = f"""Subject: {subject}

EXECUTIVE VALUE PROPOSITION FOR {comp_name.upper()}

1. The Current Challenge:
Teams in {comp_industry} frequently encounter friction with {comp_pain}, draining productive selling hours from front-line revenue teams.

2. The AI SDR Solution:
Our autonomous research and document intelligence platform aggregates real-time company insights, parses customer collaterals via RAG, and personalizes outreach at scale.

3. Quantifiable Business Impact:
• 70% reduction in pre-call prospect research time
• 3x higher response rate through context-grounded citations
• Rapid 2-week time-to-value with zero rip-and-replace required.

Next Step: Let's schedule a 15-minute technical briefing to evaluate fit for {comp_name}."""

    elif message_type == 'linkedin':
        subject = f"LinkedIn InMail for {comp_name}"
        content = f"""Hi {target_role}, impressed by {comp_name}'s leadership in the {comp_industry} space! We're helping commercial leaders address {comp_pain} with automated intelligence workflows. Would love to connect and share a 2-minute summary if you're open to it!"""

    elif message_type == 'call_script':
        subject = f"Phone Call Pitch for {comp_name}"
        content = f"""[Cold Call Script - Target: {target_role} at {comp_name}]

1. OPENER (First 10 Seconds):
"Hi {target_role}, this is [Your Name] from AI SDR Copilot. I know I caught you in the middle of your day—do you have 30 seconds for me to share why I reached out?"

2. HOOK & PAIN ALIGNMENT (Next 20 Seconds):
"We partner with sales leaders in {comp_industry} who tell us that {comp_pain} is slowing down their pipeline velocity."

3. QUALIFYING QUESTION:
"How is your team currently preparing pre-meeting account intelligence before critical sales calls?"

4. CALL TO ACTION (CTA):
"I'd love to schedule a concise 10-minute briefing next Thursday morning to show you what we've mapped out for {comp_name}. Does 10:00 AM work on your calendar?"
"""

    elif message_type == 'meeting_req':
        subject = f"Meeting Request: Strategic Intelligence Briefing for {comp_name}"
        content = f"""Subject: {subject}

Dear {target_role},

I would like to invite you to a private 15-minute executive briefing tailored specifically for {comp_name}.

Briefing Agenda:
• Industry benchmark comparison against {comp_industry} standards.
• Actionable strategies for mitigating {comp_pain}.
• Live walkthrough of account-specific intelligence recommendations.

Please let me know if Tuesday at 11:00 AM or Wednesday at 3:00 PM fits your calendar.

Sincerely,

[Your Name]
AI SDR Copilot"""

    else:
        subject = f"Outreach for {comp_name}"
        content = f"Custom personalized outreach generated for {comp_name} ({comp_industry})."

    return {"subject": subject, "content": content}


def export_as_txt(title: str, content: str) -> bytes:
    """Generates downloadable plain text buffer."""
    output = f"=== {title.upper()} ===\n\n{content}\n\nGenerated by AI SDR Copilot Enterprise"
    return output.encode('utf-8')


def export_as_pdf(title: str, content: str) -> bytes:
    """
    Generates a clean downloadable PDF buffer using ReportLab.
    """
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=45,
            leftMargin=45,
            topMargin=45,
            bottomMargin=45
        )
        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            'OutreachTitle',
            parent=styles['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=16,
            leading=20,
            textColor=colors.HexColor("#0F2942"),
            spaceAfter=10
        )
        body_style = ParagraphStyle(
            'OutreachBody',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=10,
            leading=15,
            textColor=colors.HexColor("#1F2937"),
            spaceAfter=8
        )

        elements = [
            Paragraph(title, title_style),
            HRFlowable(width="100%", thickness=1, color=colors.HexColor("#1A56DB"), spaceAfter=14)
        ]

        lines = content.split('\n')
        for line in lines:
            line_str = line.strip()
            if line_str:
                escaped = line_str.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                elements.append(Paragraph(escaped, body_style))
            else:
                elements.append(Spacer(1, 6))

        elements.append(Spacer(1, 15))
        elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#E5E7EB"), spaceAfter=8))
        elements.append(Paragraph("Generated by AI SDR Copilot Enterprise • Confidential Sales Collateral", body_style))

        doc.build(elements)
        buffer.seek(0)
        return buffer.getvalue()
    except Exception as e:
        logger.warning(f"ReportLab PDF export fallback: {e}")
        return export_as_txt(title, content)
