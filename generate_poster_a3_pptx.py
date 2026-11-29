import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

def build_a3_portrait_poster():
    prs = Presentation()
    # A3 Portrait Dimensions in Inches: 11.693" x 16.535" (297mm x 420mm)
    prs.slide_width = Inches(11.693)
    prs.slide_height = Inches(16.535)
    
    # Color Palette: Deep Luxury Slate & Electric Tech Accents
    BG_DARK = RGBColor(9, 13, 26)           # #090D1A
    CARD_BG = RGBColor(17, 24, 39)          # #111827
    CARD_INNER = RGBColor(26, 34, 52)       # #1A2234
    CARD_BORDER = RGBColor(45, 62, 105)     # #2D3E69
    
    ACCENT_BLUE = RGBColor(59, 130, 246)    # #3B82F6
    ACCENT_CYAN = RGBColor(6, 182, 212)     # #06B6D4
    ACCENT_EMERALD = RGBColor(16, 185, 129) # #10B981
    ACCENT_AMBER = RGBColor(245, 158, 11)   # #F59E0B
    ACCENT_PURPLE = RGBColor(168, 85, 247)  # #A855F7
    ACCENT_RED = RGBColor(239, 68, 68)      # #EF4444
    
    TEXT_WHITE = RGBColor(255, 255, 255)
    TEXT_LIGHT = RGBColor(226, 232, 240)    # Slate 200
    TEXT_MUTED = RGBColor(148, 163, 184)    # Slate 400
    
    FONT_HEADING = 'Segoe UI'
    FONT_BODY = 'Segoe UI'

    blank_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank_layout)

    # 1. Background Fill
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(11.693), Inches(16.535))
    bg.fill.solid()
    bg.fill.fore_color.rgb = BG_DARK
    bg.line.fill.background()

    # Top Accent Stripe
    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(11.693), Inches(0.12))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = ACCENT_CYAN
    stripe.line.fill.background()

    def add_card(left, top, width, height, bg_col=CARD_BG, border_col=CARD_BORDER):
        shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
        shape.fill.solid()
        shape.fill.fore_color.rgb = bg_col
        if border_col:
            shape.line.color.rgb = border_col
            shape.line.width = Pt(1.5)
        else:
            shape.line.fill.background()
        return shape

    # =========================================================================
    # HEADER SECTION (Top 0.25 to 2.4 Inches)
    # =========================================================================
    header_card = add_card(0.4, 0.25, 10.893, 2.15, bg_col=CARD_BG, border_col=CARD_BORDER)

    # Left: Title & Project Identity
    tx_title = slide.shapes.add_textbox(Inches(0.55), Inches(0.35), Inches(6.5), Inches(1.95))
    tf_t = tx_title.text_frame
    tf_t.word_wrap = True
    tf_t.margin_left = tf_t.margin_right = tf_t.margin_top = tf_t.margin_bottom = 0

    p_inst = tf_t.paragraphs[0]
    p_inst.text = "ST JOSEPH ENGINEERING COLLEGE · DEPT. OF COMPUTER APPLICATIONS"
    p_inst.font.name = FONT_HEADING
    p_inst.font.size = Pt(18)
    p_inst.font.bold = True
    p_inst.font.color.rgb = ACCENT_CYAN

    p_proj = tf_t.add_paragraph()
    p_proj.text = "adhyayanShiksha (ClassroomAi)"
    p_proj.font.name = FONT_HEADING
    p_proj.font.size = Pt(38)  # Headings >= 36pt
    p_proj.font.bold = True
    p_proj.font.color.rgb = TEXT_WHITE
    p_proj.space_before = Pt(2)

    p_sub = tf_t.add_paragraph()
    p_sub.text = "Autonomous Lecture Intelligence Platform & Live WebRTC Virtual Classroom"
    p_sub.font.name = FONT_BODY
    p_sub.font.size = Pt(18)
    p_sub.font.color.rgb = TEXT_LIGHT
    p_sub.space_before = Pt(2)

    p_meta = tf_t.add_paragraph()
    p_meta.text = "MCA 3rd Sem · Project to Product Competition · 100% Static Single Slide"
    p_meta.font.name = FONT_BODY
    p_meta.font.size = Pt(18)
    p_meta.font.bold = True
    p_meta.font.color.rgb = ACCENT_EMERALD
    p_meta.space_before = Pt(2)

    # Right: Team 07 & Guide Info Card
    add_card(7.2, 0.35, 3.95, 1.95, bg_col=CARD_INNER, border_col=None)
    tx_team = slide.shapes.add_textbox(Inches(7.35), Inches(0.42), Inches(3.65), Inches(1.8))
    tf_tm = tx_team.text_frame
    tf_tm.word_wrap = True
    tf_tm.margin_left = tf_tm.margin_right = tf_tm.margin_top = tf_tm.margin_bottom = 0

    p_th = tf_tm.paragraphs[0]
    p_th.text = "TEAM 07 (PROJECT BATCH - 5 MEMBERS)"
    p_th.font.name = FONT_HEADING
    p_th.font.size = Pt(18)
    p_th.font.bold = True
    p_th.font.color.rgb = ACCENT_CYAN

    t_mems = [
        "1. N Suhan Amin (4SO25MC067) - AI Lead",
        "2. Yashasween Gowda (4SO25MC115) - WebRTC",
        "3. Vignesh Shenoy (4SO25MC098) - Backend",
        "4. Rachel D'Souza (4SO25MC074) - Frontend",
        "5. Mohammad Kaif (4SO25MC052) - DevOps"
    ]
    for tm in t_mems:
        p_m = tf_tm.add_paragraph()
        p_m.text = tm
        p_m.font.name = FONT_BODY
        p_m.font.size = Pt(18)
        p_m.font.color.rgb = TEXT_LIGHT
        p_m.space_before = Pt(1)

    p_gd = tf_tm.add_paragraph()
    p_gd.text = "Guide: Ms. Jayashree M, Asst. Professor"
    p_gd.font.name = FONT_BODY
    p_gd.font.size = Pt(18)
    p_gd.font.bold = True
    p_gd.font.color.rgb = ACCENT_AMBER
    p_gd.space_before = Pt(2)

    # =========================================================================
    # 2x2 GRID OF 4 STRUCTURAL PILLARS (Top: 2.55", Height: 13.05")
    # Left Col: 0.4" to 5.65" (Width: 5.25")
    # Right Col: 6.04" to 11.29" (Width: 5.25")
    # Top Row: 2.55" to 8.95" (Height: 6.4")
    # Bottom Row: 9.15" to 15.55" (Height: 6.4")
    # =========================================================================
    COL_W = 5.25
    ROW_H = 6.4
    LEFT_C1 = 0.4
    LEFT_C2 = 6.04
    TOP_R1 = 2.55
    TOP_R2 = 9.15

    # -------------------------------------------------------------------------
    # PILLAR 1: THE PRODUCT PITCH (Top-Left)
    # -------------------------------------------------------------------------
    add_card(LEFT_C1, TOP_R1, COL_W, ROW_H)

    tx_p1_h = slide.shapes.add_textbox(Inches(LEFT_C1 + 0.2), Inches(TOP_R1 + 0.15), Inches(COL_W - 0.4), Inches(0.9))
    tf1 = tx_p1_h.text_frame
    tf1.word_wrap = True
    p1 = tf1.paragraphs[0]
    p1.text = "1. THE PRODUCT PITCH"
    p1.font.name = FONT_HEADING
    p1.font.size = Pt(36)  # Mandate >= 36pt
    p1.font.bold = True
    p1.font.color.rgb = ACCENT_CYAN

    p1_s = tf1.add_paragraph()
    p1_s.text = "Problem Statement, Target User Base & Core Value"
    p1_s.font.name = FONT_BODY
    p1_s.font.size = Pt(18)
    p1_s.font.color.rgb = TEXT_MUTED

    # Inner Card 1: Problem Statement
    add_card(LEFT_C1 + 0.18, TOP_R1 + 1.15, COL_W - 0.36, 2.35, bg_col=CARD_INNER, border_col=None)
    tx_pr = slide.shapes.add_textbox(Inches(LEFT_C1 + 0.28), Inches(TOP_R1 + 1.2), Inches(COL_W - 0.56), Inches(2.25))
    tf_pr = tx_pr.text_frame
    tf_pr.word_wrap = True
    p_pr_h = tf_pr.paragraphs[0]
    p_pr_h.text = "PROBLEM STATEMENT (THE GAP)"
    p_pr_h.font.name = FONT_HEADING
    p_pr_h.font.size = Pt(18)
    p_pr_h.font.bold = True
    p_pr_h.font.color.rgb = ACCENT_RED

    probs = [
        "• Cognitive Decay: Students forget 85% of complex lecture concepts in 48h.",
        "• Ephemeral Video Calls: Zoom & Meet produce passive video graveyards.",
        "• Faculty Saturation: Lecturers waste 12+ hrs/wk answering repeat doubts."
    ]
    for pb in probs:
        p_x = tf_pr.add_paragraph()
        p_x.text = pb
        p_x.font.name = FONT_BODY
        p_x.font.size = Pt(18)
        p_x.font.color.rgb = TEXT_LIGHT
        p_x.space_before = Pt(2)

    # Inner Card 2: Target User Base & Value Proposition
    add_card(LEFT_C1 + 0.18, TOP_R1 + 3.65, COL_W - 0.36, 2.55, bg_col=CARD_INNER, border_col=None)
    tx_vp = slide.shapes.add_textbox(Inches(LEFT_C1 + 0.28), Inches(TOP_R1 + 3.7), Inches(COL_W - 0.56), Inches(2.45))
    tf_vp = tx_vp.text_frame
    tf_vp.word_wrap = True
    p_vp_h = tf_vp.paragraphs[0]
    p_vp_h.text = "CORE VALUE PROPOSITION & USERS"
    p_vp_h.font.name = FONT_HEADING
    p_vp_h.font.size = Pt(18)
    p_vp_h.font.bold = True
    p_vp_h.font.color.rgb = ACCENT_EMERALD

    vals = [
        "• Target Audience: MCA/STEM Colleges, Educators, 24/7 Student Learners.",
        "• Unified Live + AI: WebRTC live class + autonomous post-lecture RAG.",
        "• Zero Faculty Work: Transcripts, notes & quizzes generated on call end.",
        "• Digital Lecturer Twin: Voice-cloned tutor (Fish Audio) answering doubts."
    ]
    for vl in vals:
        p_y = tf_vp.add_paragraph()
        p_y.text = vl
        p_y.font.name = FONT_BODY
        p_y.font.size = Pt(18)
        p_y.font.color.rgb = TEXT_LIGHT
        p_y.space_before = Pt(2)

    # -------------------------------------------------------------------------
    # PILLAR 2: TECHNICAL ARCHITECTURE (Top-Right)
    # -------------------------------------------------------------------------
    add_card(LEFT_C2, TOP_R1, COL_W, ROW_H)

    tx_p2_h = slide.shapes.add_textbox(Inches(LEFT_C2 + 0.2), Inches(TOP_R1 + 0.15), Inches(COL_W - 0.4), Inches(0.9))
    tf2 = tx_p2_h.text_frame
    tf2.word_wrap = True
    p2 = tf2.paragraphs[0]
    p2.text = "2. TECHNICAL ARCHITECTURE"
    p2.font.name = FONT_HEADING
    p2.font.size = Pt(36)  # Mandate >= 36pt
    p2.font.bold = True
    p2.font.color.rgb = ACCENT_CYAN

    p2_s = tf2.add_paragraph()
    p2_s.text = "Live WebRTC Online Classroom & AI Ingestion Core"
    p2_s.font.name = FONT_BODY
    p2_s.font.size = Pt(18)
    p2_s.font.color.rgb = TEXT_MUTED

    # Inner Card 1: 5-Layer Stack
    add_card(LEFT_C2 + 0.18, TOP_R1 + 1.15, COL_W - 0.36, 3.5, bg_col=CARD_INNER, border_col=None)
    tx_ar = slide.shapes.add_textbox(Inches(LEFT_C2 + 0.28), Inches(TOP_R1 + 1.2), Inches(COL_W - 0.56), Inches(3.4))
    tf_ar = tx_ar.text_frame
    tf_ar.word_wrap = True
    p_ar_h = tf_ar.paragraphs[0]
    p_ar_h.text = "SYSTEM ARCHITECTURE PIPELINE"
    p_ar_h.font.name = FONT_HEADING
    p_ar_h.font.size = Pt(18)
    p_ar_h.font.bold = True
    p_ar_h.font.color.rgb = ACCENT_BLUE

    layers = [
        "• L1: React 19 Client: Canvas, WebRTC MediaStream, video grid.",
        "• L2: WebRTC SFU (LiveKit): Sub-220ms streaming, simulcast (NEW).",
        "• L3: Acoustic Ingestion: Silero VAD + Whisper large-v3-turbo STT.",
        "• L4: RAG Engine: FastAPI, FAISS dense vector search, Neo4j graphs.",
        "• L5: Voice Twin Synth: Fish Audio zero-shot TTS + Teacher LoRA."
    ]
    for ly in layers:
        p_l = tf_ar.add_paragraph()
        p_l.text = ly
        p_l.font.name = FONT_BODY
        p_l.font.size = Pt(18)
        p_l.font.color.rgb = TEXT_LIGHT
        p_l.space_before = Pt(2)

    # Inner Card 2: Benchmarks
    add_card(LEFT_C2 + 0.18, TOP_R1 + 4.8, COL_W - 0.36, 1.4, bg_col=CARD_BG, border_col=ACCENT_CYAN)
    tx_bm = slide.shapes.add_textbox(Inches(LEFT_C2 + 0.28), Inches(TOP_R1 + 4.85), Inches(COL_W - 0.56), Inches(1.3))
    tf_bm = tx_bm.text_frame
    tf_bm.word_wrap = True
    p_bm_h = tf_bm.paragraphs[0]
    p_bm_h.text = "ARCHITECTURAL PERFORMANCE BENCHMARKS"
    p_bm_h.font.name = FONT_HEADING
    p_bm_h.font.size = Pt(18)
    p_bm_h.font.bold = True
    p_bm_h.font.color.rgb = ACCENT_CYAN

    p_bm1 = tf_bm.add_paragraph()
    p_bm1.text = "• Live SFU Latency: < 220 ms  |  Speech Accuracy: 96.4%"
    p_bm1.font.name = FONT_BODY
    p_bm1.font.size = Pt(18)
    p_bm1.font.color.rgb = TEXT_WHITE
    p_bm1.space_before = Pt(1)

    p_bm2 = tf_bm.add_paragraph()
    p_bm2.text = "• RAG Retrieval: < 450 ms  |  Cloned Voice TTFB: < 1.2 s"
    p_bm2.font.name = FONT_BODY
    p_bm2.font.size = Pt(18)
    p_bm2.font.color.rgb = TEXT_WHITE
    p_bm2.space_before = Pt(1)

    # -------------------------------------------------------------------------
    # PILLAR 3: AGILE PROJECT MANAGEMENT (Bottom-Left)
    # -------------------------------------------------------------------------
    add_card(LEFT_C1, TOP_R2, COL_W, ROW_H)

    tx_p3_h = slide.shapes.add_textbox(Inches(LEFT_C1 + 0.2), Inches(TOP_R2 + 0.15), Inches(COL_W - 0.4), Inches(0.9))
    tf3 = tx_p3_h.text_frame
    tf3.word_wrap = True
    p3 = tf3.paragraphs[0]
    p3.text = "3. AGILE MANAGEMENT"
    p3.font.name = FONT_HEADING
    p3.font.size = Pt(36)  # Mandate >= 36pt
    p3.font.bold = True
    p3.font.color.rgb = ACCENT_CYAN

    p3_s = tf3.add_paragraph()
    p3_s.text = "Work Breakdown Structure, Team Allocation & Sprints"
    p3_s.font.name = FONT_BODY
    p3_s.font.size = Pt(18)
    p3_s.font.color.rgb = TEXT_MUTED

    # Inner Card 1: WBS & Resource Allocation
    add_card(LEFT_C1 + 0.18, TOP_R2 + 1.15, COL_W - 0.36, 2.7, bg_col=CARD_INNER, border_col=None)
    tx_ag = slide.shapes.add_textbox(Inches(LEFT_C1 + 0.28), Inches(TOP_R2 + 1.2), Inches(COL_W - 0.56), Inches(2.6))
    tf_ag = tx_ag.text_frame
    tf_ag.word_wrap = True
    p_ag_h = tf_ag.paragraphs[0]
    p_ag_h.text = "WBS & TEAM ALLOCATION (5 MEMBERS)"
    p_ag_h.font.name = FONT_HEADING
    p_ag_h.font.size = Pt(18)
    p_ag_h.font.bold = True
    p_ag_h.font.color.rgb = ACCENT_AMBER

    ag_tasks = [
        "• Suhan (Lead): AI & RAG architecture, FAISS vector search.",
        "• Yashasween: WebRTC SFU media pipeline & real-time video.",
        "• Vignesh: FastAPI REST endpoints, PostgreSQL schemas & auth.",
        "• Rachel: React 19 UI/UX, responsive classroom layout & CSS.",
        "• Kaif: Docker containerization, AWS cloud deploy & financials."
    ]
    for at in ag_tasks:
        p_t = tf_ag.add_paragraph()
        p_t.text = at
        p_t.font.name = FONT_BODY
        p_t.font.size = Pt(18)
        p_t.font.color.rgb = TEXT_LIGHT
        p_t.space_before = Pt(1)

    # Inner Card 2: 10-Week Sprint Gantt
    add_card(LEFT_C1 + 0.18, TOP_R2 + 4.0, COL_W - 0.36, 2.2, bg_col=CARD_INNER, border_col=None)
    tx_gt = slide.shapes.add_textbox(Inches(LEFT_C1 + 0.28), Inches(TOP_R2 + 4.05), Inches(COL_W - 0.56), Inches(2.1))
    tf_gt = tx_gt.text_frame
    tf_gt.word_wrap = True
    p_gt_h = tf_gt.paragraphs[0]
    p_gt_h.text = "DEVELOPMENT SPRINTS (10-WEEK GANTT)"
    p_gt_h.font.name = FONT_HEADING
    p_gt_h.font.size = Pt(18)
    p_gt_h.font.bold = True
    p_gt_h.font.color.rgb = ACCENT_EMERALD

    sprint_list = [
        "• S1 (W1-2): System Design, DB Schemas, WebRTC SFU PoC.",
        "• S2 (W3-4): Audio Demuxer, Silero VAD, Whisper Transcription.",
        "• S3 (W5-6): FAISS Vector Index, Contextual RAG, Auto-Notes.",
        "• S4 (W7-8): Voice Cloning (Fish Audio), Teacher Persona LoRA.",
        "• S5 (W9-10): End-to-End Stress Testing, AWS Deploy, TCO Audit."
    ]
    for sp in sprint_list:
        p_s = tf_gt.add_paragraph()
        p_s.text = sp
        p_s.font.name = FONT_BODY
        p_s.font.size = Pt(18)
        p_s.font.color.rgb = TEXT_LIGHT
        p_s.space_before = Pt(1)

    # -------------------------------------------------------------------------
    # PILLAR 4: FINANCIAL BLUEPRINT (Bottom-Right)
    # -------------------------------------------------------------------------
    add_card(LEFT_C2, TOP_R2, COL_W, ROW_H)

    tx_p4_h = slide.shapes.add_textbox(Inches(LEFT_C2 + 0.2), Inches(TOP_R2 + 0.15), Inches(COL_W - 0.4), Inches(0.9))
    tf4 = tx_p4_h.text_frame
    tf4.word_wrap = True
    p4 = tf4.paragraphs[0]
    p4.text = "4. FINANCIAL BLUEPRINT"
    p4.font.name = FONT_HEADING
    p4.font.size = Pt(36)  # Mandate >= 36pt
    p4.font.bold = True
    p4.font.color.rgb = ACCENT_CYAN

    p4_s = tf4.add_paragraph()
    p4_s.text = "Cloud Infra Estimation, TCO & Monetization"
    p4_s.font.name = FONT_BODY
    p4_s.font.size = Pt(18)
    p4_s.font.color.rgb = TEXT_MUTED

    # Inner Card 1: AWS Pricing & TCO
    add_card(LEFT_C2 + 0.18, TOP_R2 + 1.15, COL_W - 0.36, 2.7, bg_col=CARD_INNER, border_col=None)
    tx_fn = slide.shapes.add_textbox(Inches(LEFT_C2 + 0.28), Inches(TOP_R2 + 1.2), Inches(COL_W - 0.56), Inches(2.6))
    tf_fn = tx_fn.text_frame
    tf_fn.word_wrap = True
    p_fn_h = tf_fn.paragraphs[0]
    p_fn_h.text = "AWS CLOUD INFRA & TCO (1,000 STUDENTS)"
    p_fn_h.font.name = FONT_HEADING
    p_fn_h.font.size = Pt(18)
    p_fn_h.font.bold = True
    p_fn_h.font.color.rgb = ACCENT_AMBER

    fin_lines = [
        "• EC2 App & WebRTC SFU (c6g.xlarge): $68 / mo",
        "• GPU Inference: Whisper/RAG (g4dn.xlarge): $115 / mo",
        "• RDS PostgreSQL (db.t4g.small) + S3 Storage: $56 / mo",
        "• Total Monthly Cloud OpEx: $239 / mo (~INR 19,800)",
        "• Year 1 TCO: $4,200  |  Unit Cost: $0.35 / student / mo"
    ]
    for fl in fin_lines:
        p_f = tf_fn.add_paragraph()
        p_f.text = fl
        p_f.font.name = FONT_BODY
        p_f.font.size = Pt(18)
        p_f.font.color.rgb = ACCENT_CYAN if "Total" in fl else TEXT_LIGHT
        p_f.space_before = Pt(1)

    # Inner Card 2: Monetization & Value Model
    add_card(LEFT_C2 + 0.18, TOP_R2 + 4.0, COL_W - 0.36, 2.2, bg_col=CARD_INNER, border_col=None)
    tx_mn = slide.shapes.add_textbox(Inches(LEFT_C2 + 0.28), Inches(TOP_R2 + 4.05), Inches(COL_W - 0.56), Inches(2.1))
    tf_mn = tx_mn.text_frame
    tf_mn.word_wrap = True
    p_mn_h = tf_mn.paragraphs[0]
    p_mn_h.text = "MONETIZATION & UNIT ECONOMICS"
    p_mn_h.font.name = FONT_HEADING
    p_mn_h.font.size = Pt(18)
    p_mn_h.font.bold = True
    p_mn_h.font.color.rgb = ACCENT_EMERALD

    mon_lines = [
        "• B2B Institutional SaaS: INR 180 ($2.15) / student / semester.",
        "• Unit Economics: 74% Gross Margin after cloud & AI costs.",
        "• Break-Even Point: 380 active students (1 single MCA dept).",
        "• Open Source Stack: FastAPI, React 19, LiveKit = $0 Licensing.",
        "• Enterprise Add-On: Canvas, Moodle & Blackboard LMS integration."
    ]
    for ml in mon_lines:
        p_m = tf_mn.add_paragraph()
        p_m.text = ml
        p_m.font.name = FONT_BODY
        p_m.font.size = Pt(18)
        p_m.font.color.rgb = TEXT_LIGHT
        p_m.space_before = Pt(1)

    # =========================================================================
    # BOTTOM FOOTER BAR (Top: 15.65", Height: 0.65")
    # =========================================================================
    footer_card = add_card(0.4, 15.65, 10.893, 0.65, bg_col=CARD_BG, border_col=CARD_BORDER)
    tx_ft = slide.shapes.add_textbox(Inches(0.55), Inches(15.68), Inches(10.6), Inches(0.58))
    tf_ft = tx_ft.text_frame
    tf_ft.word_wrap = True
    tf_ft.margin_left = tf_ft.margin_right = tf_ft.margin_top = tf_ft.margin_bottom = 0

    p_ft = tf_ft.paragraphs[0]
    p_ft.text = "AUDIT SPECIFICATION: A3 Portrait Single-Slide  •  Headings ≥ 36pt  •  Body ≥ 18pt  •  100% Static (Zero Animation/Video)  •  Dual Presenters"
    p_ft.font.name = FONT_HEADING
    p_ft.font.size = Pt(18)
    p_ft.font.bold = True
    p_ft.font.color.rgb = ACCENT_CYAN

    # Save presentation
    out_path = os.path.join(os.getcwd(), "digital_poster_a3_portrait.pptx")
    prs.save(out_path)
    print(f"Successfully generated A3 Portrait PPTX: {out_path}")

if __name__ == "__main__":
    build_a3_portrait_poster()
