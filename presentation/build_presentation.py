"""
Build a clean, minimalist, professional 6-slide (~3-minute) PowerPoint deck (.pptx)
with embedded speaker notes and workspace visuals.
"""
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

REPO = Path(r"c:\Users\xadam\OneDrive\Documents\Research")
ASSETS = REPO / "presentation" / "assets"
OUT_PPTX = REPO / "presentation" / "Speed_Misperception_AR_Presentation.pptx"

# Restrained minimalist palette
C_WHITE = RGBColor(255, 255, 255)
C_NAVY = RGBColor(27, 54, 93)       # #1B365D primary accent
C_SLATE = RGBColor(30, 41, 59)      # #1E293B dark text
C_MUTED = RGBColor(100, 116, 139)   # #64748B secondary text
C_BORDER = RGBColor(203, 213, 225)  # #CBD5E1 subtle divider
C_LIGHT = RGBColor(248, 250, 252)   # #F8FAFC subtle card bg
C_TINT = RGBColor(239, 246, 255)    # #EFF6FF light navy tint
C_BLUE = RGBColor(37, 99, 235)      # #2563EB secondary accent
C_DONE_BG = RGBColor(236, 253, 245) # #ECFDF5 subtle green badge bg
C_DONE_TX = RGBColor(21, 128, 61)   # #15803D muted green badge text

FONT_MAIN = "Segoe UI"

SPEAKER_NOTES = [
    # Slide 1
    (
        "[0:00 - 0:15 | ~15 sec]\n"
        "Hello everyone. Today I will give a brief overview of our research on predictive modeling "
        "of human speed misperception, share our simulator progress so far, and outline our next "
        "steps for dynamic AR peripheral mitigation."
    ),
    # Slide 2
    (
        "[0:15 - 0:50 | ~35 sec]\n"
        "When drivers travel without checking a speedometer, their perceived speed drifts depending on "
        "road geometry and visual surroundings. Tunnels, open bridges, rural highways, and tight urban "
        "curves each alter peripheral optical flow, creating a measurable Speed Gap—actual speed minus "
        "target speed.\n\n"
        "Our research has two phases. In Phase 1, we quantify and model this Speed Gap across road "
        "environments at an 80 km/h target. In Phase 2, we will use that model to drive subtle AR "
        "peripheral cues in VR to subconsciously correct speed without pulling the driver's eyes off the road."
    ),
    # Slide 3
    (
        "[0:50 - 1:25 | ~35 sec]\n"
        "Here is our experimental setup in BeamNG.drive. We mapped and customized a 20-kilometer route "
        "on the Tokyo Shuto Expressway C1, segmented into six environmental zones—including tunnels, "
        "bridges, rural expressways, and dense urban roads—totaling over 4,400 ground-truth points.\n\n"
        "We standardized on the Bruckell Bastion and built a custom in-game key toggle: pressing G "
        "instantly hides or shows both the analog speedometer and RPM needles along with the digital "
        "readout. This lets participants do a short 80 km/h calibration drive first, then switch "
        "seamlessly into the blind test."
    ),
    # Slide 4
    (
        "[1:25 - 2:00 | ~35 sec]\n"
        "To collect and process trials automatically, we built an end-to-end telemetry pipeline. "
        "A native BeamNG protocol streams speed, position, throttle, brake, and steering angle over "
        "UDP at 10 Hz. Our Python runner snaps the vehicle to the route in real time using a 2D KDTree "
        "and auto-stops at the 20-kilometer finish line.\n\n"
        "Below are sample outputs from a pilot validation run showing our longitudinal speed profile "
        "with zone shading and the zone-by-zone Speed Gap boxplot. The pipeline also generates throttle, "
        "steering curvature, and cohort-averaged plots automatically."
    ),
    # Slide 5
    (
        "[2:00 - 2:40 | ~40 sec]\n"
        "Looking ahead to Phase 2, our goal is to mitigate speed misperception using dynamic AR "
        "peripheral visual cues inside a VR headset. As shown on the left, the driver's central field "
        "of view stays completely clear; subtle optical-flow cues appear only in the left and right "
        "periphery. When the model predicts over-speeding, cue flow speeds up to nudge the driver "
        "to ease off—and slows down if they under-speed.\n\n"
        "On the right is the closed-loop architecture: live telemetry feeds our Phase 1 predictive model, "
        "which modulates an OpenXR or SteamVR peripheral overlay in real time."
    ),
    # Slide 6
    (
        "[2:40 - 3:00 | ~20 sec]\n"
        "To summarize our roadmap: our simulator environment, gauge toggle, and 10 Hz analysis pipeline "
        "are complete. Next, we will recruit participants to collect our baseline blind-driving dataset, "
        "fit the predictive model linking Speed Gap to road zones and steering demand, and finally "
        "evaluate how effectively dynamic AR peripheral cues reduce speed drift. Thank you—I am happy "
        "to take any questions."
    ),
]


def set_slide_bg(slide, color=C_WHITE):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, left, top, width, height, fill_color=None, line_color=None, line_pt=1.0, rounded=False, corner=0.06):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    shp.shadow.inherit = False
    if rounded:
        shp.adjustments[0] = corner
    if fill_color is not None:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill_color
    else:
        shp.fill.background()
    if line_color is not None:
        shp.line.color.rgb = line_color
        shp.line.width = Pt(line_pt)
    else:
        shp.line.fill.background()
    return shp


def add_textbox(slide, left, top, width, height, text="", font_size=14, bold=False,
                color=C_SLATE, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = FONT_MAIN
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    return tb


def add_picture_fit(slide, img_path, left, top, max_w, max_h, border_color=None, border_pt=0.75):
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    box_ratio = max_w / max_h
    if ratio > box_ratio:
        w = max_w
        h = max_w / ratio
        x = left
        y = top + (max_h - h) / 2
    else:
        h = max_h
        w = max_h * ratio
        x = left + (max_w - w) / 2
        y = top
    pic = slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))
    if border_color is not None:
        pic.line.color.rgb = border_color
        pic.line.width = Pt(border_pt)
    return pic


def add_header_and_footer(slide, title, section_tag, slide_num, total_slides=6):
    # Subtle top section tag
    add_textbox(slide, 0.65, 0.28, 6.0, 0.28, section_tag.upper(), font_size=9.5, bold=True, color=C_MUTED)
    # Main slide title
    add_textbox(slide, 0.65, 0.50, 12.0, 0.55, title, font_size=24, bold=True, color=C_NAVY)
    # Thin horizontal rule
    add_rect(slide, 0.65, 1.12, 12.03, 0.015, fill_color=C_BORDER)
    # Subtle footer line & slide number
    add_rect(slide, 0.65, 7.05, 12.03, 0.01, fill_color=C_BORDER)
    add_textbox(slide, 0.65, 7.11, 8.5, 0.28,
                "Predictive Modeling of Speed Misperception & Dynamic AR Mitigation",
                font_size=8.5, color=C_MUTED)
    add_textbox(slide, 11.4, 7.11, 1.28, 0.28, f"{slide_num} / {total_slides}",
                font_size=8.5, bold=True, color=C_MUTED, align=PP_ALIGN.RIGHT)


def add_notes(slide, text):
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = text


def build_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: TITLE SLIDE
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1)

    # Restrained left vertical navy accent rule
    add_rect(s1, 0.70, 1.55, 0.08, 3.65, fill_color=C_NAVY)

    add_textbox(s1, 1.05, 1.55, 11.2, 0.35, "RESEARCH PROGRESS & AR IMPLEMENTATION PLAN",
                font_size=11, bold=True, color=C_MUTED)
    add_textbox(s1, 1.05, 2.00, 11.2, 1.65,
                "Predictive Modeling of Speed Misperception\nand Mitigation via Dynamic AR Peripheral Cues",
                font_size=34, bold=True, color=C_NAVY)
    add_textbox(s1, 1.05, 3.72, 10.5, 0.50,
                "Baseline Driving Simulation in BeamNG.drive  |  Tokyo Shuto Expressway C1 (20.0 km)",
                font_size=16, color=C_MUTED)

    # Clean 2-phase overview strip
    add_rect(s1, 1.05, 4.55, 4.35, 0.62, fill_color=C_TINT, line_color=C_NAVY, line_pt=1.0, rounded=True)
    add_textbox(s1, 1.22, 4.65, 4.05, 0.42, "Phase 1: Baseline Speed Gap Modeling",
                font_size=13, bold=True, color=C_NAVY, valign=MSO_ANCHOR.MIDDLE)

    add_textbox(s1, 5.45, 4.65, 0.55, 0.42, "→", font_size=18, bold=True, color=C_MUTED,
                align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    add_rect(s1, 6.05, 4.55, 4.65, 0.62, fill_color=C_LIGHT, line_color=C_BORDER, line_pt=1.0, rounded=True)
    add_textbox(s1, 6.22, 4.65, 4.35, 0.42, "Phase 2: Dynamic AR Peripheral Mitigation",
                font_size=13, bold=True, color=C_SLATE, valign=MSO_ANCHOR.MIDDLE)

    add_rect(s1, 0.70, 6.85, 11.93, 0.012, fill_color=C_BORDER)
    add_textbox(s1, 0.70, 6.95, 8.0, 0.30, "Perceptual Psychology  ·  Human Factors  ·  VR / AR Driving Simulation",
                font_size=10, color=C_MUTED)
    add_notes(s1, SPEAKER_NOTES[0])

    # =========================================================================
    # SLIDE 2: PROJECT OVERVIEW
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    set_slide_bg(s2)
    add_header_and_footer(s2, "Project Overview", "01 / Introduction", 2)

    # Left column: 3 crisp short blocks + formula card
    items_s2 = [
        ("Problem", "Speed perception drifts without gauges"),
        ("Hypothesis", "Road geometry & curvature skew optical flow"),
        ("Objective", "Predict bias & correct subconsciously in VR"),
    ]
    y_cur = 1.50
    for head, body in items_s2:
        add_rect(s2, 0.65, y_cur + 0.06, 0.06, 0.78, fill_color=C_NAVY)
        add_textbox(s2, 0.85, y_cur, 3.8, 0.34, head, font_size=14.5, bold=True, color=C_NAVY)
        add_textbox(s2, 0.85, y_cur + 0.36, 3.8, 0.56, body, font_size=13.5, color=C_SLATE)
        y_cur += 1.25

    # Compact key metric box
    add_rect(s2, 0.65, 5.42, 4.0, 1.15, fill_color=C_LIGHT, line_color=C_BORDER, line_pt=1.0, rounded=True)
    add_textbox(s2, 0.85, 5.54, 3.6, 0.30, "CORE METRIC", font_size=9.5, bold=True, color=C_MUTED)
    add_textbox(s2, 0.85, 5.82, 3.6, 0.38, "Speed Gap = v_actual − v_target", font_size=14, bold=True, color=C_NAVY)
    add_textbox(s2, 0.85, 6.20, 3.6, 0.28, "Target baseline: 80.0 km/h", font_size=11.5, color=C_MUTED)

    # Right column: clean vector-quality overview diagram
    add_picture_fit(s2, ASSETS / "overview_diagram.png", 4.95, 1.42, 7.75, 5.20)
    add_notes(s2, SPEAKER_NOTES[1])

    # =========================================================================
    # SLIDE 3: PROGRESS — EXPERIMENTAL COURSE & VEHICLE SETUP
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    set_slide_bg(s3)
    add_header_and_footer(s3, "Progress: Course & Vehicle Setup", "02 / Progress So Far", 3)

    # Top row: Environment collage (left) + 2D Course Map (right)
    add_picture_fit(s3, ASSETS / "env_collage.png", 0.65, 1.32, 7.10, 4.30)
    add_picture_fit(s3, ASSETS / "route_map.png", 7.95, 1.32, 4.73, 4.30)

    # Bottom clean 3-card summary strip
    cards_s3 = [
        ("20.0 km Course", "Tokyo C1 · 6 zones · 4,410 reference points"),
        ("Bruckell Bastion", "Live 'G'-key toggle hides Speedo + RPM"),
        ("Study Protocol", "80 km/h prep drive → Blind cockpit trial"),
    ]
    cx = 0.65
    cw = 3.85
    for title_c, desc_c in cards_s3:
        add_rect(s3, cx, 5.82, cw, 1.00, fill_color=C_LIGHT, line_color=C_BORDER, line_pt=1.0, rounded=True)
        add_textbox(s3, cx + 0.16, 5.92, cw - 0.32, 0.34, title_c, font_size=13, bold=True, color=C_NAVY)
        add_textbox(s3, cx + 0.16, 6.28, cw - 0.32, 0.44, desc_c, font_size=11.5, color=C_SLATE)
        cx += cw + 0.24

    add_notes(s3, SPEAKER_NOTES[2])

    # =========================================================================
    # SLIDE 4: PROGRESS — TELEMETRY & ANALYSIS PIPELINE
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    set_slide_bg(s4)
    add_header_and_footer(s4, "Progress: Telemetry & Analysis Pipeline", "02 / Progress So Far", 4)

    # Top horizontal pipeline strip
    add_picture_fit(s4, ASSETS / "pipeline_strip.png", 0.65, 1.28, 12.03, 1.35)

    # Real workspace plots side-by-side (pilot validation outputs)
    speed_plot = REPO / "user_study" / "analysis_outputs" / "individual" / "individual_Test1_longitudinal_speed_profile.png"
    box_plot = REPO / "user_study" / "analysis_outputs" / "individual" / "individual_Test1_speed_gap_by_zone_boxplot.png"

    add_textbox(s4, 0.65, 2.75, 6.45, 0.28, "Longitudinal Speed Profile (Pilot Validation Run)",
                font_size=11, bold=True, color=C_SLATE)
    add_picture_fit(s4, speed_plot, 0.65, 3.05, 6.65, 3.25, border_color=C_BORDER, border_pt=0.8)

    add_textbox(s4, 7.52, 2.75, 5.15, 0.28, "Speed Gap by Environmental Zone",
                font_size=11, bold=True, color=C_SLATE)
    add_picture_fit(s4, box_plot, 7.52, 3.05, 5.16, 3.25, border_color=C_BORDER, border_pt=0.8)

    # Compact caption strip
    add_rect(s4, 0.65, 6.42, 12.03, 0.48, fill_color=C_LIGHT, line_color=C_BORDER, line_pt=0.8, rounded=True)
    add_textbox(s4, 0.85, 6.49, 11.6, 0.34,
                "10 Hz Metrics Logged:  Speed (km/h)  ·  Speed Gap  ·  Throttle (%)  ·  Brake (%)  ·  Steering Angle (°)  ·  Auto Individual & Cohort Averaging",
                font_size=10.5, color=C_SLATE, valign=MSO_ANCHOR.MIDDLE)
    add_notes(s4, SPEAKER_NOTES[3])

    # =========================================================================
    # SLIDE 5: FUTURE PLAN — DYNAMIC AR PERIPHERAL MITIGATION
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    set_slide_bg(s5)
    add_header_and_footer(s5, "Phase 2: Dynamic AR Implementation Plan", "03 / Future AR Architecture", 5)

    # Clean diagram (VR cockpit peripheral concept + closed-loop system)
    add_picture_fit(s5, ASSETS / "ar_concept_diagram.png", 0.65, 1.32, 12.03, 4.30)

    # 3 crisp design pillars at bottom
    pillars = [
        ("Peripheral-Only Cues", "Zero central road occlusion"),
        ("Adaptive Flow Pacing", "Cue velocity tracks predicted Speed Gap"),
        ("VR Integration", "BeamNG VR + OpenXR / SteamVR overlay"),
    ]
    px = 0.65
    pw = 3.85
    for p_title, p_sub in pillars:
        add_rect(s5, px, 5.82, pw, 1.00, fill_color=C_TINT, line_color=C_BORDER, line_pt=1.0, rounded=True)
        add_textbox(s5, px + 0.16, 5.92, pw - 0.32, 0.34, p_title, font_size=13, bold=True, color=C_NAVY)
        add_textbox(s5, px + 0.16, 6.28, pw - 0.32, 0.44, p_sub, font_size=11.5, color=C_SLATE)
        px += pw + 0.24

    add_notes(s5, SPEAKER_NOTES[4])

    # =========================================================================
    # SLIDE 6: ROADMAP & NEXT STEPS
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    set_slide_bg(s6)
    add_header_and_footer(s6, "Roadmap & Next Steps", "04 / Timeline", 6)

    milestones = [
        ("1. Sim & Pipeline", "COMPLETED", C_DONE_BG, C_DONE_TX, [
            "20 km Tokyo C1 map",
            "Bastion 'G'-key toggle",
            "10 Hz UDP & plot suite",
        ]),
        ("2. Baseline Study", "NEXT", C_TINT, C_BLUE, [
            "Recruit study cohort",
            "Blind 80 km/h trials",
            "6-zone telemetry dataset",
        ]),
        ("3. Predictive Model", "PLANNED", C_LIGHT, C_MUTED, [
            "Quantify zone speed bias",
            "Correlate steering curvature",
            "Real-time gap estimator",
        ]),
        ("4. AR Evaluation", "FINAL PHASE", C_LIGHT, C_MUTED, [
            "Deploy VR peripheral cues",
            "A/B test vs. baseline",
            "Measure Speed Gap reduction",
        ]),
    ]

    # Connecting line behind cards
    add_rect(s6, 1.8, 3.60, 9.7, 0.03, fill_color=C_BORDER)

    mx = 0.65
    mw = 2.83
    for idx, (m_title, badge, b_bg, b_tx, bullets) in enumerate(milestones):
        card_edge = C_NAVY if idx in (0, 1) else C_BORDER
        add_rect(s6, mx, 1.75, mw, 3.70, fill_color=C_WHITE, line_color=card_edge, line_pt=1.4 if idx <= 1 else 1.0, rounded=True)

        # Status badge
        add_rect(s6, mx + 0.18, 1.95, 1.35, 0.32, fill_color=b_bg, line_color=None, rounded=True)
        add_textbox(s6, mx + 0.18, 1.95, 1.35, 0.32, badge, font_size=9, bold=True, color=b_tx,
                    align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

        # Milestone title
        add_textbox(s6, mx + 0.18, 2.42, mw - 0.36, 0.45, m_title, font_size=14.5, bold=True, color=C_NAVY)
        add_rect(s6, mx + 0.18, 2.92, mw - 0.36, 0.012, fill_color=C_BORDER)

        # Short bullet list
        by = 3.12
        for b in bullets:
            add_textbox(s6, mx + 0.18, by, mw - 0.36, 0.58, f"•  {b}", font_size=12, color=C_SLATE)
            by += 0.68

        mx += mw + 0.24

    # Bottom minimalist summary / Q&A bar
    add_rect(s6, 0.65, 5.88, 12.03, 0.85, fill_color=C_LIGHT, line_color=C_BORDER, line_pt=1.0, rounded=True)
    add_textbox(s6, 0.90, 6.02, 8.6, 0.56,
                "Goal: Subconsciously stabilize driver speed through adaptive peripheral AR.",
                font_size=14, bold=True, color=C_NAVY, valign=MSO_ANCHOR.MIDDLE)
    add_textbox(s6, 9.65, 6.02, 2.8, 0.56,
                "Thank you — Questions?",
                font_size=14, bold=True, color=C_MUTED, align=PP_ALIGN.RIGHT, valign=MSO_ANCHOR.MIDDLE)

    add_notes(s6, SPEAKER_NOTES[5])

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PPTX))
    print("Saved presentation:", OUT_PPTX)


if __name__ == "__main__":
    build_deck()
