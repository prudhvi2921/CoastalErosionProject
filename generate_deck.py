import sys
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

def create_deck():
    prs = Presentation()
    # 16:9 widescreen dimensions
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_slide_layout = prs.slide_layouts[6]

    # Theme Colors
    BG_DARK = RGBColor(15, 23, 42)       # Slate 900 #0f172a
    BG_CARD = RGBColor(30, 41, 59)       # Slate 800 #1e293b
    BG_CARD_LIGHT = RGBColor(51, 65, 85) # Slate 700 #334155
    BORDER_CYAN = RGBColor(14, 165, 233) # Sky 500 #0ea5e9
    TEAL_ACCENT = RGBColor(20, 184, 166) # Teal 500 #14b8a6
    CYAN_LIGHT = RGBColor(56, 189, 248)  # Sky 400 #38bdf8
    WHITE = RGBColor(255, 255, 255)
    GRAY_TEXT = RGBColor(148, 163, 184)  # Slate 400
    LIGHT_GRAY = RGBColor(203, 213, 225) # Slate 300

    # Risk Colors
    COLOR_LOW = RGBColor(13, 148, 136)      # Teal #0d9488
    COLOR_MOD = RGBColor(217, 119, 6)       # Amber #d97706
    COLOR_HIGH = RGBColor(234, 88, 12)      # Orange #ea580c
    COLOR_VHIGH = RGBColor(220, 38, 38)     # Red #dc2626

    def add_slide_background(slide, title="", category="COASTAL EROSION INTELLIGENCE SYSTEM"):
        # Dark Background
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
        bg.fill.solid()
        bg.fill.fore_color.rgb = BG_DARK
        bg.line.fill.background()

        if title:
            # Category Badge / Subtitle
            cat_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.7), Inches(0.4))
            tf_cat = cat_box.text_frame
            tf_cat.word_wrap = True
            p_cat = tf_cat.paragraphs[0]
            p_cat.text = category.upper()
            p_cat.font.name = "Arial"
            p_cat.font.size = Pt(11)
            p_cat.font.bold = True
            p_cat.font.color.rgb = CYAN_LIGHT

            # Slide Title
            title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.7), Inches(11.7), Inches(0.8))
            tf_t = title_box.text_frame
            tf_t.word_wrap = True
            p_t = tf_t.paragraphs[0]
            p_t.text = title
            p_t.font.name = "Arial"
            p_t.font.size = Pt(24)
            p_t.font.bold = True
            p_t.font.color.rgb = WHITE

            # Accent line under title
            line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.5), Inches(2.5), Inches(0.04))
            line.fill.solid()
            line.fill.fore_color.rgb = TEAL_ACCENT
            line.line.fill.background()

    # ==========================================
    # SLIDE 1: Title Slide
    # ==========================================
    s1 = prs.slides.add_slide(blank_slide_layout)
    bg1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    bg1.fill.solid()
    bg1.fill.fore_color.rgb = BG_DARK
    bg1.line.fill.background()

    # Decorative header card
    glow = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.2), Inches(11.733), Inches(5.1))
    glow.fill.solid()
    glow.fill.fore_color.rgb = BG_CARD
    glow.line.color.rgb = BORDER_CYAN
    glow.line.width = Pt(1.5)

    # Title Text Inside Card
    tb = s1.shapes.add_textbox(Inches(1.3), Inches(1.6), Inches(10.7), Inches(4.3))
    tf = tb.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    p0.text = "ENVIRONMENTAL INTELLIGENCE PLATFORM"
    p0.font.name = "Arial"
    p0.font.size = Pt(13)
    p0.font.bold = True
    p0.font.color.rgb = CYAN_LIGHT
    p0.space_after = Pt(14)

    p1 = tf.add_paragraph()
    p1.text = "Coastal Erosion Prediction &\nEnvironmental Risk Assessment"
    p1.font.name = "Arial"
    p1.font.size = Pt(32)
    p1.font.bold = True
    p1.font.color.rgb = WHITE
    p1.space_after = Pt(16)

    p2 = tf.add_paragraph()
    p2.text = "A full-stack predictive system for shoreline retreat forecasting, dynamic survey validation, configurable risk classification, and decision support."
    p2.font.name = "Arial"
    p2.font.size = Pt(15)
    p2.font.color.rgb = LIGHT_GRAY
    p2.space_after = Pt(28)

    p3 = tf.add_paragraph()
    p3.text = "Key Components: React + TypeScript Frontend  |  FastAPI / Java Spring Boot  |  Scikit-Learn Regression  |  PDF Dossiers"
    p3.font.name = "Arial"
    p3.font.size = Pt(13)
    p3.font.color.rgb = TEAL_ACCENT
    p3.font.bold = True

    # ==========================================
    # SLIDE 2: Problem Statement
    # ==========================================
    s2 = prs.slides.add_slide(blank_slide_layout)
    add_slide_background(s2, "The Problem: Why Coastal Erosion Intelligence is Urgent")

    # 3 Cards for Problems
    problems = [
        ("01. Accelerating Land Loss", 
         "Climate change, sea-level rise, and intense cyclones are accelerating shoreline retreat, threatening coastal habitats, human settlements, and critical infrastructure.",
         "High Vulnerability"),
        ("02. Fragmented Survey Data", 
         "Historical coastal measurements exist in heterogeneous, unvalidated CSV/Excel spreadsheets with missing coordinate tags, inconsistent timestamps, and format discrepancies.",
         "Data Bottleneck"),
        ("03. Delayed Decision-Making", 
         "Authorities and environmental planners lack fast, automated tools to model multi-year erosion rates and trigger timely, location-specific mitigation interventions.",
         "Reactive vs Proactive")
    ]

    for i, (p_title, p_desc, p_badge) in enumerate(problems):
        card_x = Inches(0.8 + i * 3.98)
        card = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, card_x, Inches(1.9), Inches(3.75), Inches(4.8))
        card.fill.solid()
        card.fill.fore_color.rgb = BG_CARD
        card.line.color.rgb = BG_CARD_LIGHT
        card.line.width = Pt(1)

        tb = s2.shapes.add_textbox(card_x + Inches(0.2), Inches(2.1), Inches(3.35), Inches(4.4))
        tf = tb.text_frame
        tf.word_wrap = True

        p_badge_para = tf.paragraphs[0]
        p_badge_para.text = p_badge.upper()
        p_badge_para.font.name = "Arial"
        p_badge_para.font.size = Pt(10)
        p_badge_para.font.bold = True
        p_badge_para.font.color.rgb = TEAL_ACCENT
        p_badge_para.space_after = Pt(10)

        p_t = tf.add_paragraph()
        p_t.text = p_title
        p_t.font.name = "Arial"
        p_t.font.size = Pt(18)
        p_t.font.bold = True
        p_t.font.color.rgb = WHITE
        p_t.space_after = Pt(14)

        p_d = tf.add_paragraph()
        p_d.text = p_desc
        p_d.font.name = "Arial"
        p_d.font.size = Pt(13)
        p_d.font.color.rgb = LIGHT_GRAY

    # ==========================================
    # SLIDE 3: Proposed Solution
    # ==========================================
    s3 = prs.slides.add_slide(blank_slide_layout)
    add_slide_background(s3, "The Solution: Automated Environmental Intelligence Platform")

    solutions = [
        ("Dynamic Ingestion & Validation", "Upload any coastal survey CSV. Automatic discovery of time, position, and location columns with row-level error validation.", TEAL_ACCENT),
        ("Statistical & ML Forecasting", "Scikit-Learn linear regression models shoreline retreat slope, R² fit reliability, and multi-year future projections (1-20 yrs).", CYAN_LIGHT),
        ("Configurable Risk Engine", "Evaluates retreat rates against customizable threshold bands: Low (<1m/y), Moderate (1-2m/y), High (2-3m/y), Very High (>=3m/y).", RGBColor(251, 146, 60)),
        ("Actionable Output & Reports", "Interactive geospatial Leaflet maps, multi-year time-series charts, and formal ReportLab engineering PDF dossiers.", RGBColor(167, 139, 250))
    ]

    for i, (s_title, s_desc, s_color) in enumerate(solutions):
        row = i // 2
        col = i % 2
        cx = Inches(0.8 + col * 5.95)
        cy = Inches(1.9 + row * 2.5)

        card = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, cy, Inches(5.75), Inches(2.25))
        card.fill.solid()
        card.fill.fore_color.rgb = BG_CARD
        card.line.color.rgb = s_color
        card.line.width = Pt(1)

        tb = s3.shapes.add_textbox(cx + Inches(0.25), cy + Inches(0.18), Inches(5.25), Inches(1.9))
        tf = tb.text_frame
        tf.word_wrap = True

        p_t = tf.paragraphs[0]
        p_t.text = s_title
        p_t.font.name = "Arial"
        p_t.font.size = Pt(17)
        p_t.font.bold = True
        p_t.font.color.rgb = s_color
        p_t.space_after = Pt(8)

        p_d = tf.add_paragraph()
        p_d.text = s_desc
        p_d.font.name = "Arial"
        p_d.font.size = Pt(13)
        p_d.font.color.rgb = LIGHT_GRAY

    # ==========================================
    # SLIDE 4: System Architecture
    # ==========================================
    s4 = prs.slides.add_slide(blank_slide_layout)
    add_slide_background(s4, "Layered Microservices Architecture")

    layers = [
        ("1. Presentation Layer (Frontend)", "React 18 + TypeScript + Vite + Tailwind CSS\nInteractive Leaflet geospatial map pins, Recharts historical & forecast curves, responsive 5-screen navigation.", TEAL_ACCENT),
        ("2. REST API Engine Layer", "FastAPI (Python) & Java Spring Boot Orchestration\nClean REST v1 endpoints (/datasets, /predictions, /risk, /reports) with Pydantic / DTO validation and SQLite store.", CYAN_LIGHT),
        ("3. Analytics & Prediction Engine", "Scikit-Learn + Pandas + NumPy Modeling\nLinear regression slope computation, multi-year horizon projections, dynamic R² quality scoring.", RGBColor(251, 146, 60)),
        ("4. Reporting & Export Service", "ReportLab PDF Engine & CSV Streams\nGenerates formal engineering assessment PDFs with charts, risk matrices, and projection tables.", RGBColor(167, 139, 250))
    ]

    for i, (l_title, l_desc, l_color) in enumerate(layers):
        cy = Inches(1.8 + i * 1.28)
        card = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), cy, Inches(11.733), Inches(1.15))
        card.fill.solid()
        card.fill.fore_color.rgb = BG_CARD
        card.line.color.rgb = l_color
        card.line.width = Pt(1)

        tb = s4.shapes.add_textbox(Inches(1.05), cy + Inches(0.08), Inches(11.2), Inches(1.0))
        tf = tb.text_frame
        tf.word_wrap = True

        p_t = tf.paragraphs[0]
        p_t.text = l_title
        p_t.font.name = "Arial"
        p_t.font.size = Pt(15)
        p_t.font.bold = True
        p_t.font.color.rgb = l_color
        p_t.space_after = Pt(3)

        p_d = tf.add_paragraph()
        p_d.text = l_desc
        p_d.font.name = "Arial"
        p_d.font.size = Pt(12)
        p_d.font.color.rgb = LIGHT_GRAY

    # ==========================================
    # SLIDE 5: Frontend Implementation
    # ==========================================
    s5 = prs.slides.add_slide(blank_slide_layout)
    add_slide_background(s5, "Frontend Implementation: 5 Core Modules")

    fe_modules = [
        ("Executive Dashboard", "High-level summary cards, total monitored transects, critical high-risk segments, and system health status."),
        ("Survey Workspace", "Drag-and-drop CSV dataset uploader, column mapping auto-detector, sample dataset loader, and raw data viewer."),
        ("Prediction Studio", "Interactive forecast horizon slider (1–20 yrs), linear regression equation display, R² fit indicator, and time-series charts."),
        ("Risk Explorer & Map", "Geospatial Leaflet map with interactive color-coded risk pins, coordinate popups, and mitigation action guidance."),
        ("Reports & Exports", "One-click download of formal engineering PDF assessments and projected CSV datasets for municipal use.")
    ]

    for i, (m_title, m_desc) in enumerate(fe_modules):
        cy = Inches(1.8 + i * 1.05)
        card = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), cy, Inches(11.733), Inches(0.95))
        card.fill.solid()
        card.fill.fore_color.rgb = BG_CARD
        card.line.color.rgb = BG_CARD_LIGHT
        card.line.width = Pt(1)

        tb = s5.shapes.add_textbox(Inches(1.05), cy + Inches(0.06), Inches(11.2), Inches(0.85))
        tf = tb.text_frame
        tf.word_wrap = True

        p_t = tf.paragraphs[0]
        p_t.text = f"• {m_title}: "
        p_t.font.name = "Arial"
        p_t.font.size = Pt(14)
        p_t.font.bold = True
        p_t.font.color.rgb = CYAN_LIGHT

        # Append inline description
        run = p_t.add_run()
        run.text = m_desc
        run.font.name = "Arial"
        run.font.size = Pt(13)
        run.font.bold = False
        run.font.color.rgb = LIGHT_GRAY

    # ==========================================
    # SLIDE 6: Backend & Machine Learning
    # ==========================================
    s6 = prs.slides.add_slide(blank_slide_layout)
    add_slide_background(s6, "Backend & Machine Learning Implementation")

    be_cards = [
        ("FastAPI / Spring Boot REST Endpoints", 
         "• Modular REST API with Pydantic and Java DTO contracts\n• /api/v1/datasets (upload, validate, preprocess)\n• /api/v1/predictions/run (regression fit & horizon forecast)\n• /api/v1/risk/assess & /config/thresholds (dynamic threshold update)\n• /api/v1/reports/{runId}/pdf (ReportLab streaming)",
         TEAL_ACCENT),
        ("Scikit-Learn ML & Analytics Pipeline", 
         "• Dynamic Column Identification (Year, Shoreline Position, Location)\n• Linear Regression Fit: Calculates slope m (retreat rate in m/year)\n• Goodness-of-Fit: R² evaluation for prediction confidence\n• Future Horizon Extrapolation: Projections for 1 to 20 years\n• Threshold Evaluation: Maps retreat rate to actionable risk category",
         CYAN_LIGHT)
    ]

    for i, (b_title, b_desc, b_color) in enumerate(be_cards):
        cx = Inches(0.8 + i * 5.95)
        card = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, Inches(1.9), Inches(5.75), Inches(4.8))
        card.fill.solid()
        card.fill.fore_color.rgb = BG_CARD
        card.line.color.rgb = b_color
        card.line.width = Pt(1.5)

        tb = s6.shapes.add_textbox(cx + Inches(0.25), Inches(2.1), Inches(5.25), Inches(4.4))
        tf = tb.text_frame
        tf.word_wrap = True

        p_t = tf.paragraphs[0]
        p_t.text = b_title
        p_t.font.name = "Arial"
        p_t.font.size = Pt(17)
        p_t.font.bold = True
        p_t.font.color.rgb = b_color
        p_t.space_after = Pt(14)

        for line in b_desc.split("\n"):
            p_l = tf.add_paragraph()
            p_l.text = line
            p_l.font.name = "Arial"
            p_l.font.size = Pt(12)
            p_l.font.color.rgb = LIGHT_GRAY
            p_l.space_after = Pt(6)

    # ==========================================
    # SLIDE 7: End-to-End Workflow Pipeline
    # ==========================================
    s7 = prs.slides.add_slide(blank_slide_layout)
    add_slide_background(s7, "End-to-End Data & Prediction Pipeline")

    steps = [
        ("Step 1", "CSV Ingestion", "Upload survey CSV; parse headers & data rows."),
        ("Step 2", "Validation", "Auto-detect columns & flag validation issues."),
        ("Step 3", "ML Regression", "Fit Linear Regression model; compute annual rate & R²."),
        ("Step 4", "Risk Scoring", "Evaluate against active configurable threshold bands."),
        ("Step 5", "Delivery", "Render Leaflet map pins & stream PDF report.")
    ]

    for i, (step_num, step_name, step_desc) in enumerate(steps):
        cx = Inches(0.8 + i * 2.38)
        card = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, Inches(2.2), Inches(2.2), Inches(4.2))
        card.fill.solid()
        card.fill.fore_color.rgb = BG_CARD
        card.line.color.rgb = TEAL_ACCENT if i % 2 == 0 else CYAN_LIGHT
        card.line.width = Pt(1)

        tb = s7.shapes.add_textbox(cx + Inches(0.12), Inches(2.4), Inches(1.96), Inches(3.8))
        tf = tb.text_frame
        tf.word_wrap = True

        p_num = tf.paragraphs[0]
        p_num.text = step_num.upper()
        p_num.font.name = "Arial"
        p_num.font.size = Pt(11)
        p_num.font.bold = True
        p_num.font.color.rgb = TEAL_ACCENT if i % 2 == 0 else CYAN_LIGHT
        p_num.space_after = Pt(8)

        p_t = tf.add_paragraph()
        p_t.text = step_name
        p_t.font.name = "Arial"
        p_t.font.size = Pt(16)
        p_t.font.bold = True
        p_t.font.color.rgb = WHITE
        p_t.space_after = Pt(10)

        p_d = tf.add_paragraph()
        p_d.text = step_desc
        p_d.font.name = "Arial"
        p_d.font.size = Pt(12)
        p_d.font.color.rgb = LIGHT_GRAY

    # ==========================================
    # SLIDE 8: Configurable Risk Matrix
    # ==========================================
    s8 = prs.slides.add_slide(blank_slide_layout)
    add_slide_background(s8, "Configurable Risk Matrix & Action Guidance")

    # Table layout
    rows = 5
    cols = 4
    left = Inches(0.8)
    top = Inches(1.9)
    width = Inches(11.733)
    height = Inches(4.8)

    table_shape = s8.shapes.add_table(rows, cols, left, top, width, height)
    table = table_shape.table

    table.columns[0].width = Inches(2.2)
    table.columns[1].width = Inches(2.0)
    table.columns[2].width = Inches(3.0)
    table.columns[3].width = Inches(4.533)

    headers = ["Risk Level", "Retreat Rate", "Action Priority", "Recommended Strategy"]
    for col_idx, h in enumerate(headers):
        cell = table.cell(0, col_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = BG_CARD_LIGHT
        tf = cell.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = h
        p.font.name = "Arial"
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = WHITE

    matrix_data = [
        ("LOW RISK", "< 1.0 m/year", "Routine Monitoring", "Vegetative dune buffers, seasonal satellite profiling, setback zoning.", COLOR_LOW),
        ("MODERATE RISK", "1.0 - 2.0 m/year", "Active Dune Care", "Sand fence trapping, native grass planting (Spinifex), 100m buffer zone.", COLOR_MOD),
        ("HIGH RISK", "2.0 - 3.0 m/year", "Targeted Nourishment", "Programmed beach nourishment, geotextile revetments, municipal hazard zoning.", COLOR_HIGH),
        ("VERY HIGH RISK", ">= 3.0 m/year", "Urgent Structural Action", "Emergency submerged breakwaters, rock revetments, managed retreat plan.", COLOR_VHIGH)
    ]

    for row_idx, (r_level, r_rate, r_pri, r_rec, r_color) in enumerate(matrix_data, start=1):
        # Level Cell
        cell0 = table.cell(row_idx, 0)
        cell0.fill.solid()
        cell0.fill.fore_color.rgb = BG_CARD
        tf0 = cell0.text_frame
        p0 = tf0.paragraphs[0]
        p0.text = r_level
        p0.font.name = "Arial"
        p0.font.size = Pt(13)
        p0.font.bold = True
        p0.font.color.rgb = r_color

        # Rate Cell
        cell1 = table.cell(row_idx, 1)
        cell1.fill.solid()
        cell1.fill.fore_color.rgb = BG_CARD
        tf1 = cell1.text_frame
        p1 = tf1.paragraphs[0]
        p1.text = r_rate
        p1.font.name = "Arial"
        p1.font.size = Pt(13)
        p1.font.color.rgb = WHITE

        # Priority Cell
        cell2 = table.cell(row_idx, 2)
        cell2.fill.solid()
        cell2.fill.fore_color.rgb = BG_CARD
        tf2 = cell2.text_frame
        p2 = tf2.paragraphs[0]
        p2.text = r_pri
        p2.font.name = "Arial"
        p2.font.size = Pt(13)
        p2.font.color.rgb = LIGHT_GRAY

        # Recommendation Cell
        cell3 = table.cell(row_idx, 3)
        cell3.fill.solid()
        cell3.fill.fore_color.rgb = BG_CARD
        tf3 = cell3.text_frame
        p3 = tf3.paragraphs[0]
        p3.text = r_rec
        p3.font.name = "Arial"
        p3.font.size = Pt(12)
        p3.font.color.rgb = LIGHT_GRAY

    # ==========================================
    # SLIDE 9: Value & Business Impact
    # ==========================================
    s9 = prs.slides.add_slide(blank_slide_layout)
    add_slide_background(s9, "Platform Value & Real-World Impact")

    impacts = [
        ("Instant Decision Support", "Converts raw survey data into verified 1-20 year retreat projections in seconds, replacing manual spreadsheet workflows."),
        ("Configurable Risk Governance", "Customizable threshold parameters adapt seamlessly to regional environmental policies and municipal safety codes."),
        ("Geospatial & Visual Clarity", "Interactive Leaflet maps and Recharts time-series make complex erosion data intuitive for non-technical stakeholders."),
        ("Engineering-Grade Reports", "Generates standardized ReportLab PDF documentation complete with charts and mitigation recommendations.")
    ]

    for i, (i_title, i_desc) in enumerate(impacts):
        row = i // 2
        col = i % 2
        cx = Inches(0.8 + col * 5.95)
        cy = Inches(1.9 + row * 2.5)

        card = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, cy, Inches(5.75), Inches(2.25))
        card.fill.solid()
        card.fill.fore_color.rgb = BG_CARD
        card.line.color.rgb = BG_CARD_LIGHT
        card.line.width = Pt(1)

        tb = s9.shapes.add_textbox(cx + Inches(0.25), cy + Inches(0.2), Inches(5.25), Inches(1.85))
        tf = tb.text_frame
        tf.word_wrap = True

        p_t = tf.paragraphs[0]
        p_t.text = f"✓  {i_title}"
        p_t.font.name = "Arial"
        p_t.font.size = Pt(17)
        p_t.font.bold = True
        p_t.font.color.rgb = CYAN_LIGHT
        p_t.space_after = Pt(8)

        p_d = tf.add_paragraph()
        p_d.text = i_desc
        p_d.font.name = "Arial"
        p_d.font.size = Pt(13)
        p_d.font.color.rgb = LIGHT_GRAY

    # ==========================================
    # SLIDE 10: Conclusion & Roadmap
    # ==========================================
    s10 = prs.slides.add_slide(blank_slide_layout)
    add_slide_background(s10, "Conclusion & Future Roadmap")

    # Left card: Summary
    card_l = s10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(1.9), Inches(5.75), Inches(4.8))
    card_l.fill.solid()
    card_l.fill.fore_color.rgb = BG_CARD
    card_l.line.color.rgb = TEAL_ACCENT
    card_l.line.width = Pt(1.5)

    tb_l = s10.shapes.add_textbox(Inches(1.05), Inches(2.1), Inches(5.25), Inches(4.4))
    tf_l = tb_l.text_frame
    tf_l.word_wrap = True

    p_lt = tf_l.paragraphs[0]
    p_lt.text = "Summary of Platform"
    p_lt.font.name = "Arial"
    p_lt.font.size = Pt(18)
    p_lt.font.bold = True
    p_lt.font.color.rgb = TEAL_ACCENT
    p_lt.space_after = Pt(12)

    bullets_l = [
        "Production-ready environmental intelligence system.",
        "Seamless integration between React frontend and FastAPI / Spring Boot backend.",
        "Accurate Scikit-Learn shoreline regression modeling.",
        "Empowers coastal managers with proactive disaster prevention tools."
    ]
    for b in bullets_l:
        p = tf_l.add_paragraph()
        p.text = f"•  {b}"
        p.font.name = "Arial"
        p.font.size = Pt(13)
        p.font.color.rgb = LIGHT_GRAY
        p.space_after = Pt(8)

    # Right card: Future Scope
    card_r = s10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.75), Inches(1.9), Inches(5.75), Inches(4.8))
    card_r.fill.solid()
    card_r.fill.fore_color.rgb = BG_CARD
    card_r.line.color.rgb = CYAN_LIGHT
    card_r.line.width = Pt(1.5)

    tb_r = s10.shapes.add_textbox(Inches(7.0), Inches(2.1), Inches(5.25), Inches(4.4))
    tf_r = tb_r.text_frame
    tf_r.word_wrap = True

    p_rt = tf_r.paragraphs[0]
    p_rt.text = "Future Roadmap"
    p_rt.font.name = "Arial"
    p_rt.font.size = Pt(18)
    p_rt.font.bold = True
    p_rt.font.color.rgb = CYAN_LIGHT
    p_rt.space_after = Pt(12)

    bullets_r = [
        "Satellite AI Shoreline Extraction: Automated optical boundary detection using Sentinel-2 and Landsat APIs.",
        "Live Ocean Buoy Telemetry: Real-time tidal and wave-energy sensor integration.",
        "Deep Learning Forecasting: LSTM and Prophet modeling for storm surge anomalies.",
        "Multi-lingual & Public Alerting: SMS/WhatsApp citizen hazard warnings."
    ]
    for b in bullets_r:
        p = tf_r.add_paragraph()
        p.text = f"•  {b}"
        p.font.name = "Arial"
        p.font.size = Pt(13)
        p.font.color.rgb = LIGHT_GRAY
        p.space_after = Pt(8)

    out_path = os.path.abspath("Coastal_Erosion_System_Presentation.pptx")
    prs.save(out_path)
    print(f"Presentation saved successfully to: {out_path}")

if __name__ == "__main__":
    create_deck()
