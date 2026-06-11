import io
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
import html

def generate_pdf_report(title: str, summary: str, action_items: str, key_decisions: str, open_questions: str) -> io.BytesIO:
    """
    Generates a beautifully structured PDF document containing meeting intelligence summaries,
    action items, key decisions, and open questions.
    """
    buffer = io.BytesIO()
    
    # Page setup - 0.75 in (54 pt) margins
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=54,
        leftMargin=54,
        topMargin=54,
        bottomMargin=54
    )
    
    styles = getSampleStyleSheet()
    
    # Custom modern color palette matching our app's design system
    primary_color = colors.HexColor("#4f46e5")    # Indigo
    text_color = colors.HexColor("#1f2937")       # Dark slate
    muted_color = colors.HexColor("#6b7280")      # Neutral gray
    
    # Custom typography styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=22,
        leading=26,
        textColor=primary_color,
        spaceAfter=8
    )
    
    h1_style = ParagraphStyle(
        'DocH1',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=16,
        textColor=primary_color,
        spaceBefore=14,
        spaceAfter=6,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=14,
        textColor=text_color,
        spaceAfter=8
    )
    
    meta_style = ParagraphStyle(
        'DocMeta',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=8.5,
        leading=11,
        textColor=muted_color,
        spaceAfter=15
    )
    
    story = []
    
    # Header Title and Subtext
    story.append(Paragraph(html.escape(title), title_style))
    story.append(Paragraph("AI Video Assistant — Meeting Intelligence Summary Report", meta_style))
    story.append(Spacer(1, 8))
    
    def clean_text_for_pdf(text: str) -> str:
        if not text:
            return "None documented."
        
        # Clean basic markdown tags to simple HTML compatible with reportlab Paragraph
        cleaned = text.replace("<br>", "\n").replace("<br/>", "\n")
        lines = []
        for line in cleaned.split("\n"):
            line = line.strip()
            if not line:
                continue
            
            # Simple conversion of markdown lists
            if line.startswith("- ") or line.startswith("* "):
                line_content = line[2:]
                lines.append(f"• {html.escape(line_content)}")
            elif line.startswith("1. ") or line.startswith("2. ") or line.startswith("3. "):
                lines.append(html.escape(line))
            else:
                lines.append(html.escape(line))
        
        return "<br/>".join(lines)
        
    # Summary Section
    story.append(Paragraph("Executive Summary", h1_style))
    story.append(Paragraph(clean_text_for_pdf(summary), body_style))
    story.append(Spacer(1, 6))
    
    # Action Items Section
    story.append(Paragraph("Action Items", h1_style))
    story.append(Paragraph(clean_text_for_pdf(action_items), body_style))
    story.append(Spacer(1, 6))
    
    # Key Decisions Section
    story.append(Paragraph("Key Decisions", h1_style))
    story.append(Paragraph(clean_text_for_pdf(key_decisions), body_style))
    story.append(Spacer(1, 6))
    
    # Open Questions Section
    story.append(Paragraph("Open Questions", h1_style))
    story.append(Paragraph(clean_text_for_pdf(open_questions), body_style))
    
    # Build Document
    doc.build(story)
    
    buffer.seek(0)
    return buffer

def generate_markdown_report(title: str, summary: str, action_items: str, key_decisions: str, open_questions: str) -> str:
    """
    Generates a cleanly formatted Markdown text document of the meeting analysis.
    """
    return f"""# {title}
*AI Video Assistant — Meeting Intelligence Report*

---

## 📋 Executive Summary
{summary}

---

## ✅ Action Items
{action_items}

---

## 🔑 Key Decisions
{key_decisions}

---

## ❓ Open Questions
{open_questions}
"""
