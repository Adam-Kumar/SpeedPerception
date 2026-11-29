"""
Generate clean, minimalist, Ritsumeikan-matched diagrams (crimson #9E1B22 + charcoal #1F2937)
for the Google Slides deck (5-minute presentation, no predictive model in future work).
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

REPO = Path(r"c:\Users\xadam\OneDrive\Documents\Research")
ASSETS = REPO / "presentation" / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

# Ritsumeikan-aligned minimalist palette
CRIMSON = "#9E1B22"
CRIMSON_SOFT = "#FDF2F2"
CRIMSON_BORDER = "#D99B9E"
CHARCOAL = "#1F2937"
MUTED = "#4B5563"
LIGHT_BG = "#F8F9FA"
BORDER = "#CBD5E1"
WHITE = "#FFFFFF"

plt.rcParams["font.sans-serif"] = ["Arial", "Segoe UI", "DejaVu Sans"]


def draw_box(ax, x, y, w, h, title, sub="", fill=LIGHT_BG, edge=BORDER,
             title_color=CHARCOAL, sub_color=MUTED, lw=1.3, title_size=10.5, sub_size=8.6):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.04,rounding_size=0.12",
        facecolor=fill, edgecolor=edge, linewidth=lw,
    )
    ax.add_patch(box)
    if sub:
        ax.text(x + w / 2, y + h * 0.65, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=title_color)
        ax.text(x + w / 2, y + h * 0.28, sub, ha="center", va="center",
                fontsize=sub_size, color=sub_color)
    else:
        ax.text(x + w / 2, y + h * 0.50, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=title_color)


def draw_arrow(ax, x1, y1, x2, y2, color=CHARCOAL, lw=1.6):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="-|>,head_length=5.5,head_width=3.6",
        color=color, linewidth=lw,
    )
    ax.add_patch(arr)


# -------------------------------------------------------------------------
# 1. Slide 3: Project Overview Diagram (NO predictive model)
# -------------------------------------------------------------------------
def build_overview():
    fig, ax = plt.subplots(figsize=(7.4, 4.4), dpi=300)
    fig.patch.set_facecolor(WHITE)
    ax.set_facecolor(WHITE)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.0)
    ax.axis("off")

    # Stage 1 box
    p1 = FancyBboxPatch((0.2, 3.05), 9.6, 2.75, boxstyle="round,pad=0.04,rounding_size=0.14",
                        facecolor=LIGHT_BG, edgecolor=BORDER, linewidth=1.1, linestyle="--")
    ax.add_patch(p1)
    ax.text(0.45, 5.52, "STAGE 1 — MEASURE BASELINE SPEED MISPERCEPTION", fontsize=8.5,
            fontweight="bold", color=CHARCOAL, va="center")

    draw_box(ax, 0.5, 3.40, 2.55, 1.75, "Road Environment", "Tunnels, Bridges,\nCurves & Visual Density",
             fill=WHITE, edge=CHARCOAL, lw=1.2)
    draw_box(ax, 3.72, 3.40, 2.55, 1.75, "Optical Flow Shift", "Distorted Speed\nPerception",
             fill=WHITE, edge=CHARCOAL, lw=1.2)
    draw_box(ax, 6.95, 3.40, 2.55, 1.75, "Speed Gap", "v_actual − v_target\n(Blind Cockpit)",
             fill=CRIMSON_SOFT, edge=CRIMSON, title_color=CRIMSON, lw=1.5)

    draw_arrow(ax, 3.10, 4.28, 3.67, 4.28, color=CHARCOAL)
    draw_arrow(ax, 6.32, 4.28, 6.90, 4.28, color=CHARCOAL)

    # Stage 2 box
    p2 = FancyBboxPatch((0.2, 0.20), 9.6, 2.35, boxstyle="round,pad=0.04,rounding_size=0.14",
                        facecolor=CRIMSON_SOFT, edgecolor=CRIMSON_BORDER, linewidth=1.2)
    ax.add_patch(p2)
    ax.text(0.45, 2.27, "STAGE 2 — MITIGATION WITH CONSTANT AR CUES", fontsize=8.5,
            fontweight="bold", color=CRIMSON, va="center")

    draw_box(ax, 0.5, 0.50, 3.9, 1.45, "Constant AR Peripheral Cues", "Always-on peripheral visual\nreference in VR",
             fill=WHITE, edge=CRIMSON, title_color=CHARCOAL, lw=1.3)
    draw_box(ax, 5.6, 0.50, 3.9, 1.45, "Same-Map Re-Evaluation", "Compare Speed Gap:\nBaseline vs. AR-Assisted",
             fill=WHITE, edge=CRIMSON, title_color=CRIMSON, lw=1.3)

    draw_arrow(ax, 4.46, 1.22, 5.54, 1.22, color=CRIMSON)

    # Clean orthogonal connector from Stage 1 Speed Gap to Stage 2
    ax.plot([8.22, 8.22, 5.0, 5.0], [3.35, 2.80, 2.80, 1.55], color=MUTED, lw=1.5, solid_joinstyle="round")
    draw_arrow(ax, 5.0, 1.55, 4.46, 1.55, color=MUTED, lw=1.5)

    out = ASSETS / "gslides_overview.png"
    fig.savefig(out, dpi=300, facecolor=WHITE, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    print("Saved:", out)


# -------------------------------------------------------------------------
# 2. Slide 4: Proposed Method — 3-Step Within-Subjects Experimental Flow
# -------------------------------------------------------------------------
def build_method():
    fig, ax = plt.subplots(figsize=(11.6, 3.2), dpi=300)
    fig.patch.set_facecolor(WHITE)
    ax.set_facecolor(WHITE)
    ax.set_xlim(0, 12.0)
    ax.set_ylim(0, 3.4)
    ax.axis("off")

    steps = [
        ("1. Preparation Phase", "3–5 min Practice Drive",
         "• Separate practice road\n• Gauges ON ('G' key)\n• Calibrate feel of 80 km/h",
         LIGHT_BG, BORDER, CHARCOAL),
        ("2. Baseline Blind Trial", "20.0 km Tokyo C1 (No AR)",
         "• Speedo & RPM hidden ('G')\n• Maintain 80 km/h naturally\n• Log baseline Speed Gap",
         WHITE, CHARCOAL, CHARCOAL),
        ("3. AR-Assisted Trial", "Same 20.0 km Map (+ AR)",
         "• Constant AR peripheral cues\n• Gauges remain hidden\n• Measure same 6 zones",
         CRIMSON_SOFT, CRIMSON, CRIMSON),
        ("4. Direct Comparison", "Within-Subjects Evaluation",
         "• Baseline vs. AR Speed Gap\n• Compare throttle & steering\n• Quantify bias reduction",
         LIGHT_BG, CHARCOAL, CHARCOAL),
    ]

    xs = [0.10, 3.15, 6.20, 9.25]
    w = 2.65
    for idx, (x, (title, sub, bullets, fill, edge, tcol)) in enumerate(zip(xs, steps)):
        card = FancyBboxPatch((x, 0.20), w, 2.95, boxstyle="round,pad=0.04,rounding_size=0.14",
                              facecolor=fill, edgecolor=edge, linewidth=1.4)
        ax.add_patch(card)
        ax.text(x + w / 2, 2.82, title, ha="center", va="center", fontsize=10.5, fontweight="bold", color=tcol)
        ax.text(x + w / 2, 2.40, sub, ha="center", va="center", fontsize=8.8, fontweight="bold", color=MUTED)
        ax.plot([x + 0.22, x + w - 0.22], [2.14, 2.14], color=BORDER, lw=0.9)
        ax.text(x + 0.18, 1.94, bullets, ha="left", va="top", fontsize=8.8, color=CHARCOAL, linespacing=1.65)
        if idx < len(steps) - 1:
            draw_arrow(ax, x + w + 0.06, 1.68, xs[idx + 1] - 0.06, 1.68,
                       color=CRIMSON if idx == 1 else CHARCOAL, lw=1.6)

    out = ASSETS / "gslides_method.png"
    fig.savefig(out, dpi=300, facecolor=WHITE, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    print("Saved:", out)


# -------------------------------------------------------------------------
# 3. Slide 6: Telemetry Pipeline Strip (Ritsumeikan Crimson + Charcoal)
# -------------------------------------------------------------------------
def build_pipeline():
    fig, ax = plt.subplots(figsize=(11.8, 1.6), dpi=300)
    fig.patch.set_facecolor(WHITE)
    ax.set_facecolor(WHITE)
    ax.set_xlim(0, 12.0)
    ax.set_ylim(0, 1.6)
    ax.axis("off")

    steps = [
        ("1. BeamNG.drive", "10 Hz Native UDP\n(userStudy.lua :64256)"),
        ("2. 2D KDTree Snap", "Sub-ms Route Matching\n4,410 Centerline Points"),
        ("3. Study Logger", "Auto-Finish at 20.0 km\nCSV + Session Metadata"),
        ("4. Analysis Suite", "Speed, Throttle, Steering\n& Zone Gap Boxplots"),
    ]
    xs = [0.12, 3.14, 6.16, 9.18]
    w = 2.62
    for idx, (x, (t, s)) in enumerate(zip(xs, steps)):
        fill = CRIMSON_SOFT if idx == 3 else LIGHT_BG
        edge = CRIMSON if idx == 3 else CHARCOAL
        tcol = CRIMSON if idx == 3 else CHARCOAL
        draw_box(ax, x, 0.16, w, 1.28, t, s, fill=fill, edge=edge, title_color=tcol, lw=1.4,
                 title_size=10.5, sub_size=8.6)
        if idx < len(steps) - 1:
            draw_arrow(ax, x + w + 0.06, 0.80, xs[idx + 1] - 0.06, 0.80, color=CHARCOAL)

    out = ASSETS / "gslides_pipeline.png"
    fig.savefig(out, dpi=300, facecolor=WHITE, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    print("Saved:", out)


# -------------------------------------------------------------------------
# 4. Slide 9: Future Work — Constant AR Peripheral Cues (NO predictive model)
# -------------------------------------------------------------------------
def build_ar_future():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.6, 4.0), dpi=300, gridspec_kw={"width_ratios": [1.15, 1.0]})
    fig.patch.set_facecolor(WHITE)

    # --- Left Panel: VR Windshield Peripheral Cue Schematic ---
    ax1.set_facecolor(WHITE)
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.2)
    ax1.axis("off")

    ax1.text(5.0, 5.92, "Driver VR Field of View (Constant Peripheral Cues)",
             ha="center", va="center", fontsize=10.5, fontweight="bold", color=CHARCOAL)

    ws = FancyBboxPatch((0.4, 0.80), 9.2, 4.70, boxstyle="round,pad=0.05,rounding_size=0.28",
                        facecolor=LIGHT_BG, edgecolor=CHARCOAL, linewidth=1.7)
    ax1.add_patch(ws)

    # Horizon + perspective road
    ax1.plot([0.45, 9.55], [3.35, 3.35], color=BORDER, lw=1.0)
    road = patches.Polygon([[2.7, 0.82], [4.65, 3.35], [5.35, 3.35], [7.3, 0.82]],
                           closed=True, facecolor="#E2E8F0", edgecolor="#94A3B8", lw=1.1)
    ax1.add_patch(road)
    ax1.plot([5.0, 5.0], [1.30, 3.25], color=WHITE, lw=1.6, linestyle="--")

    # Central clear vision
    central = patches.Ellipse((5.0, 3.15), 4.1, 2.25, facecolor="none",
                              edgecolor=MUTED, linestyle=":", linewidth=1.2)
    ax1.add_patch(central)
    ax1.text(5.0, 4.55, "Central Vision Unobstructed", ha="center", va="center",
             fontsize=8.5, fontweight="bold", color=MUTED)

    # Left & Right always-on peripheral cue zones (soft crimson)
    lz = FancyBboxPatch((0.65, 1.32), 1.65, 3.80, boxstyle="round,pad=0.03,rounding_size=0.14",
                        facecolor=CRIMSON_SOFT, edgecolor=CRIMSON, linewidth=1.2, alpha=0.88)
    rz = FancyBboxPatch((7.70, 1.32), 1.65, 3.80, boxstyle="round,pad=0.03,rounding_size=0.14",
                        facecolor=CRIMSON_SOFT, edgecolor=CRIMSON, linewidth=1.2, alpha=0.88)
    ax1.add_patch(lz)
    ax1.add_patch(rz)

    for y_pos in [1.85, 2.60, 3.35, 4.10]:
        ax1.plot([1.85, 1.15, 1.85], [y_pos + 0.20, y_pos, y_pos - 0.20], color=CRIMSON, lw=2.1)
        ax1.plot([8.15, 8.85, 8.15], [y_pos + 0.20, y_pos, y_pos - 0.20], color=CRIMSON, lw=2.1)

    ax1.text(1.48, 4.80, "Always-On\nAR Cue", ha="center", va="center", fontsize=8, fontweight="bold", color=CRIMSON)
    ax1.text(8.52, 4.80, "Always-On\nAR Cue", ha="center", va="center", fontsize=8, fontweight="bold", color=CRIMSON)

    # Blind cockpit bar
    dash = patches.Polygon([[0.45, 0.80], [9.55, 0.80], [9.25, 1.24], [0.75, 1.24]],
                           closed=True, facecolor="#334155", edgecolor="none", alpha=0.9)
    ax1.add_patch(dash)
    ax1.text(5.0, 1.02, "Blind Cockpit (Speedometer & RPM Hidden)", ha="center", va="center",
             fontsize=7.8, color=WHITE, fontweight="bold")

    ax1.text(5.0, 0.35, "Constantly present peripheral reference scaled to true vehicle motion",
             ha="center", va="center", fontsize=8.4, color=MUTED, style="italic")

    # --- Right Panel: 3-Step Future Work Plan (NO predictive model) ---
    ax2.set_facecolor(WHITE)
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 6.2)
    ax2.axis("off")

    ax2.text(5.0, 5.92, "AR Implementation & Evaluation Plan",
             ha="center", va="center", fontsize=10.5, fontweight="bold", color=CHARCOAL)

    nodes = [
        (0.6, 4.15, 8.8, 1.25, "Step 1 — Collect Baseline Data (No AR)",
         "Run participants on 20.0 km Tokyo C1\nMeasure initial Speed Gap across all 6 zones",
         LIGHT_BG, CHARCOAL, CHARCOAL),
        (0.6, 2.30, 8.8, 1.25, "Step 2 — Add Constantly Present AR Cues",
         "Implement always-on peripheral visual cues in VR\nConsistent speed reference across every road zone",
         CRIMSON_SOFT, CRIMSON, CRIMSON),
        (0.6, 0.45, 8.8, 1.25, "Step 3 — Re-Measure on Same Map",
         "Repeat 20.0 km Tokyo C1 trial with AR cues active\nCompare Baseline vs. AR Speed Gap improvement",
         WHITE, CHARCOAL, CHARCOAL),
    ]

    for idx, (x, y, w, h, title, sub, fill, edge, tcol) in enumerate(nodes):
        draw_box(ax2, x, y, w, h, title, sub, fill=fill, edge=edge, title_color=tcol,
                 lw=1.4, title_size=9.8, sub_size=8.3)
        if idx < len(nodes) - 1:
            draw_arrow(ax2, 5.0, y - 0.04, 5.0, nodes[idx + 1][1] + h + 0.04,
                       color=CRIMSON if idx == 0 else CHARCOAL, lw=1.6)

    plt.tight_layout(pad=0.35)
    out = ASSETS / "gslides_ar_future.png"
    fig.savefig(out, dpi=300, facecolor=WHITE)
    plt.close(fig)
    print("Saved:", out)


if __name__ == "__main__":
    build_overview()
    build_method()
    build_pipeline()
    build_ar_future()
