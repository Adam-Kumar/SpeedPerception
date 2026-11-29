"""
Generate clean, minimalist, publication-grade diagrams and cropped workspace visuals
for the 3-minute project presentation.
"""
import os
from pathlib import Path
import cv2
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

REPO = Path(r"c:\Users\xadam\OneDrive\Documents\Research")
ASSETS = REPO / "presentation" / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

# Consistent restrained color palette
NAVY = "#1B365D"
SLATE = "#1E293B"
MUTED = "#64748B"
LIGHT_BG = "#F8FAFC"
BORDER = "#CBD5E1"
ACCENT_BLUE = "#2563EB"
ACCENT_TEAL = "#0D9488"

ZONE_COLORS = {
    "Pre-Test": "#6c757d",
    "Urban Expressway": "#00a8a8",
    "Tunnel": "#0984e3",
    "Rural Expressway": "#27ae60",
    "Bridge": "#9b59b6",
    "Urban Road": "#d4a017",
}

plt.rcParams["font.sans-serif"] = ["Segoe UI", "DejaVu Sans", "Arial"]
plt.rcParams["axes.edgecolor"] = BORDER


# -------------------------------------------------------------------------
# 1. Crop 4 authentic BeamNG Tokyo C1 environment frames cleanly (no HUD)
# -------------------------------------------------------------------------
def build_environment_collage():
    video_path = REPO / "route_mapping" / "mapping_lap_video_fixed.mp4"
    cap = cv2.VideoCapture(str(video_path))
    fps = cap.get(cv2.CAP_PROP_FPS)

    targets = [
        ("Tunnel", 60),
        ("Bridge", 268),
        ("Rural Expressway", 220),
        ("Urban Road", 390),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(7.6, 4.6), dpi=300)
    fig.patch.set_facecolor("white")
    plt.subplots_adjust(left=0.01, right=0.99, top=0.95, bottom=0.02, wspace=0.06, hspace=0.20)

    for ax, (label, sec) in zip(axes.flat, targets):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(sec * fps))
        ret, frame = cap.read()
        if not ret:
            continue
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w = frame_rgb.shape[:2]
        # Center-left crop to remove top-left FPS, top-right CTRL/ALT, bottom-right HUD speedo
        y0, y1 = int(h * 0.05), int(h * 0.94)
        x0, x1 = int(w * 0.14), int(w * 0.78)
        cropped = frame_rgb[y0:y1, x0:x1]

        ax.imshow(cropped)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_edgecolor(BORDER)
            spine.set_linewidth(1.0)
        # Clean top title with subtle colored dot indicator
        ax.set_title(label, fontsize=10.5, fontweight="bold", color=SLATE, pad=5, loc="left")

    cap.release()
    out = ASSETS / "env_collage.png"
    fig.savefig(out, dpi=300, facecolor="white")
    plt.close(fig)
    print("Saved:", out)


# -------------------------------------------------------------------------
# 2. Render 2D Ground-Truth Tokyo C1 Course Map from annotated_route.csv
# -------------------------------------------------------------------------
def build_route_map():
    df = pd.read_csv(REPO / "route_mapping" / "annotated_route.csv")
    fig, ax = plt.subplots(figsize=(5.2, 4.6), dpi=300)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    # Plot contiguous zone segments
    zones = df["environment_zone"].values
    xs = df["X"].values
    ys = df["Y"].values

    seen = set()
    start_idx = 0
    for i in range(1, len(df) + 1):
        if i == len(df) or zones[i] != zones[start_idx]:
            z = zones[start_idx]
            seg_end = min(i + 1, len(df))
            lbl = z if z not in seen else None
            seen.add(z)
            ax.plot(
                xs[start_idx:seg_end],
                ys[start_idx:seg_end],
                color=ZONE_COLORS.get(z, NAVY),
                linewidth=3.2,
                solid_capstyle="round",
                label=lbl,
            )
            start_idx = i

    # Mark Start and Finish with clean non-overlapping labels
    ax.margins(x=0.16, y=0.14)
    ax.scatter([xs[0]], [ys[0]], color=NAVY, s=65, zorder=6, edgecolors="white", linewidth=1.2)
    ax.annotate(
        "Start (0 km)",
        xy=(xs[0], ys[0]),
        xytext=(-78, -6),
        textcoords="offset points",
        fontsize=8.5,
        fontweight="bold",
        color=NAVY,
        arrowprops=dict(arrowstyle="-", color=NAVY, lw=0.9),
    )

    ax.scatter([xs[-1]], [ys[-1]], color="#DC2626", s=70, marker="s", zorder=6, edgecolors="white", linewidth=1.2)
    ax.annotate(
        "Finish (20.0 km)",
        xy=(xs[-1], ys[-1]),
        xytext=(10, -24),
        textcoords="offset points",
        fontsize=8.5,
        fontweight="bold",
        color="#DC2626",
        arrowprops=dict(arrowstyle="-", color="#DC2626", lw=0.9),
    )

    ax.set_aspect("equal", adjustable="datalim")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_edgecolor(BORDER)
        spine.set_linewidth(0.8)

    ax.set_title("Mapped 20.0 km Course (Tokyo C1)", fontsize=11, fontweight="bold", color=SLATE, pad=8)
    ax.legend(
        loc="upper left",
        frameon=True,
        facecolor="white",
        edgecolor=BORDER,
        fontsize=8,
        ncol=1,
        handlelength=1.6,
    )
    plt.tight_layout(pad=0.6)
    out = ASSETS / "route_map.png"
    fig.savefig(out, dpi=300, facecolor="white")
    plt.close(fig)
    print("Saved:", out)


# -------------------------------------------------------------------------
# 3. Slide 2: Clean Minimalist Project Overview Diagram
# -------------------------------------------------------------------------
def build_overview_diagram():
    fig, ax = plt.subplots(figsize=(7.6, 4.4), dpi=300)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.8)
    ax.axis("off")

    def draw_box(x, y, w, h, title, sub, fill=LIGHT_BG, edge=BORDER, title_color=SLATE, lw=1.4):
        box = FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.06,rounding_size=0.14",
            facecolor=fill, edgecolor=edge, linewidth=lw,
        )
        ax.add_patch(box)
        ax.text(x + w / 2, y + h * 0.65, title, ha="center", va="center",
                fontsize=10.5, fontweight="bold", color=title_color)
        ax.text(x + w / 2, y + h * 0.30, sub, ha="center", va="center",
                fontsize=8.5, color=MUTED)

    def draw_arrow(x1, y1, x2, y2, color=NAVY):
        arr = FancyArrowPatch(
            (x1, y1), (x2, y2),
            arrowstyle="-|>,head_length=6,head_width=3.8",
            color=color, linewidth=1.6,
        )
        ax.add_patch(arr)

    # Phase 1 container
    p1 = FancyBboxPatch((0.2, 2.75), 9.6, 2.75, boxstyle="round,pad=0.04,rounding_size=0.16",
                        facecolor="#F8FAFC", edgecolor="#CBD5E1", linewidth=1.1, linestyle="--")
    ax.add_patch(p1)
    ax.text(0.45, 5.22, "PHASE 1 — MODELING MISPERCEPTION (CURRENT)", fontsize=8.5,
            fontweight="bold", color=NAVY, va="center")

    draw_box(0.5, 3.15, 2.5, 1.65, "Road Context", "Tunnels, Bridges,\nCurvature & Visual Clutter", fill="white", edge=NAVY, lw=1.3)
    draw_box(3.75, 3.15, 2.5, 1.65, "Optical Flow Shift", "Distorted Human\nVelocity Perception", fill="white", edge=NAVY, lw=1.3)
    draw_box(7.0, 3.15, 2.5, 1.65, "Speed Gap", "v_actual − v_target\n(No Speedometer)", fill="#EFF6FF", edge=NAVY, title_color=NAVY, lw=1.6)

    draw_arrow(3.05, 3.98, 3.70, 3.98)
    draw_arrow(6.30, 3.98, 6.95, 3.98)

    # Phase 2 container
    p2 = FancyBboxPatch((0.2, 0.2), 9.6, 2.15, boxstyle="round,pad=0.04,rounding_size=0.16",
                        facecolor="#F0F9FF", edgecolor="#93C5FD", linewidth=1.2)
    ax.add_patch(p2)
    ax.text(0.45, 2.08, "PHASE 2 — DYNAMIC AR MITIGATION (NEXT)", fontsize=8.5,
            fontweight="bold", color=ACCENT_BLUE, va="center")

    draw_box(0.5, 0.48, 3.8, 1.32, "Predictive Model", "Predicts Zone & Curvature Bias", fill="white", edge=ACCENT_BLUE, lw=1.3)
    draw_box(5.7, 0.48, 3.8, 1.32, "AR Peripheral Cues", "Subconscious Speed Calibration in VR", fill="white", edge=ACCENT_BLUE, lw=1.3)

    draw_arrow(4.35, 1.14, 5.65, 1.14, color=ACCENT_BLUE)
    # Clean orthogonal stepped connector from Phase 1 Speed Gap -> Phase 2 Predictive Model
    ax.plot([8.25, 8.25, 4.95, 4.95], [3.10, 2.55, 2.55, 1.48], color=MUTED, lw=1.5, solid_joinstyle="round")
    step_arr = FancyArrowPatch(
        (4.95, 1.48), (4.35, 1.48),
        arrowstyle="-|>,head_length=5.5,head_width=3.5",
        color=MUTED, linewidth=1.5,
    )
    ax.add_patch(step_arr)

    out = ASSETS / "overview_diagram.png"
    fig.savefig(out, dpi=300, facecolor="white", bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print("Saved:", out)


# -------------------------------------------------------------------------
# 4. Slide 4: Clean Horizontal Telemetry Pipeline Strip
# -------------------------------------------------------------------------
def build_pipeline_diagram():
    fig, ax = plt.subplots(figsize=(11.8, 1.35), dpi=300)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 1.45)
    ax.axis("off")

    steps = [
        ("1. BeamNG.drive", "10 Hz UDP Stream\n(Port 64256)"),
        ("2. KDTree Snap", "2D Route Matching\n& Zone Tagging"),
        ("3. Session Logger", "Auto-Finish at 20 km\nCSV + Metadata"),
        ("4. Analysis Suite", "Speed, Throttle, Steer\n& Zone Boxplots"),
    ]
    xs = [0.15, 3.15, 6.15, 9.15]
    w = 2.55
    for idx, (x, (t, s)) in enumerate(zip(xs, steps)):
        fill = "#EFF6FF" if idx == 3 else LIGHT_BG
        edge = NAVY if idx in (0, 3) else BORDER
        box = FancyBboxPatch(
            (x, 0.14), w, 1.16,
            boxstyle="round,pad=0.04,rounding_size=0.12",
            facecolor=fill, edgecolor=edge, linewidth=1.4,
        )
        ax.add_patch(box)
        ax.text(x + w / 2, 0.90, t, ha="center", va="center", fontsize=10, fontweight="bold", color=NAVY)
        ax.text(x + w / 2, 0.44, s, ha="center", va="center", fontsize=8.3, color=MUTED)
        if idx < len(steps) - 1:
            arr = FancyArrowPatch(
                (x + w + 0.06, 0.72), (xs[idx + 1] - 0.06, 0.72),
                arrowstyle="-|>,head_length=5.5,head_width=3.5",
                color=NAVY, linewidth=1.5,
            )
            ax.add_patch(arr)

    out = ASSETS / "pipeline_strip.png"
    fig.savefig(out, dpi=300, facecolor="white", bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    print("Saved:", out)


# -------------------------------------------------------------------------
# 5. Slide 5: Minimalist VR Cockpit AR Peripheral Cue Concept + Control Loop
# -------------------------------------------------------------------------
def build_ar_concept_diagram():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.6, 4.1), dpi=300, gridspec_kw={"width_ratios": [1.15, 1.0]})
    fig.patch.set_facecolor("white")

    # --- Left Panel: VR Windshield Peripheral Cue Schematic ---
    ax1.set_facecolor("white")
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 6.2)
    ax1.axis("off")

    ax1.text(5.0, 5.95, "Driver VR Field of View (Peripheral Cue Concept)",
             ha="center", va="center", fontsize=10.5, fontweight="bold", color=SLATE)

    # Windshield frame
    ws = FancyBboxPatch((0.4, 0.8), 9.2, 4.7, boxstyle="round,pad=0.05,rounding_size=0.30",
                        facecolor="#F8FAFC", edgecolor=NAVY, linewidth=1.8)
    ax1.add_patch(ws)

    # Subtle horizon and perspective road
    ax1.plot([0.45, 9.55], [3.35, 3.35], color="#CBD5E1", lw=1.0)
    road_poly = patches.Polygon([[2.7, 0.82], [4.65, 3.35], [5.35, 3.35], [7.3, 0.82]],
                                closed=True, facecolor="#E2E8F0", edgecolor="#94A3B8", lw=1.1)
    ax1.add_patch(road_poly)
    # Dashed center road line (stops cleanly above dashboard)
    ax1.plot([5.0, 5.0], [1.30, 3.25], color="white", lw=1.6, linestyle="--")

    # Central clear attention zone (dotted oval)
    central = patches.Ellipse((5.0, 3.15), 4.2, 2.3, facecolor="none",
                              edgecolor=MUTED, linestyle=":", linewidth=1.2)
    ax1.add_patch(central)
    ax1.text(5.0, 4.55, "Central Vision Unobstructed", ha="center", va="center",
             fontsize=8.5, fontweight="bold", color=MUTED)

    # Left & right peripheral cue zones (shaded soft blue + optical flow chevrons)
    left_zone = FancyBboxPatch((0.65, 1.15), 1.65, 3.95, boxstyle="round,pad=0.03,rounding_size=0.15",
                               facecolor="#DBEAFE", edgecolor=ACCENT_BLUE, linewidth=1.2, alpha=0.75)
    right_zone = FancyBboxPatch((7.70, 1.15), 1.65, 3.95, boxstyle="round,pad=0.03,rounding_size=0.15",
                                facecolor="#DBEAFE", edgecolor=ACCENT_BLUE, linewidth=1.2, alpha=0.75)
    ax1.add_patch(left_zone)
    ax1.add_patch(right_zone)

    # Flowing chevron/bar cues in left & right periphery
    for y_pos in [1.75, 2.55, 3.35, 4.15]:
        # Leftward/downward motion chevrons
        ax1.plot([1.85, 1.15, 1.85], [y_pos + 0.22, y_pos, y_pos - 0.22], color=ACCENT_BLUE, lw=2.2)
        ax1.plot([8.15, 8.85, 8.15], [y_pos + 0.22, y_pos, y_pos - 0.22], color=ACCENT_BLUE, lw=2.2)

    ax1.text(1.48, 4.82, "Peripheral\nFlow Cue", ha="center", va="center", fontsize=8, fontweight="bold", color=NAVY)
    ax1.text(8.52, 4.82, "Peripheral\nFlow Cue", ha="center", va="center", fontsize=8, fontweight="bold", color=NAVY)

    # Dashboard silhouette at bottom
    dash = patches.Polygon([[0.45, 0.80], [9.55, 0.80], [9.25, 1.25], [0.75, 1.25]],
                           closed=True, facecolor="#334155", edgecolor="none", alpha=0.85)
    ax1.add_patch(dash)
    ax1.text(5.0, 1.02, "Blind Cockpit (No Speedometer / RPM Needles)", ha="center", va="center",
             fontsize=7.8, color="white", fontweight="bold")

    ax1.text(5.0, 0.35, "Faster flow rate when over-speeding  |  Slower flow rate when under-speeding",
             ha="center", va="center", fontsize=8.3, color=SLATE, style="italic")

    # --- Right Panel: Closed-Loop AR Architecture ---
    ax2.set_facecolor("white")
    ax2.set_xlim(-0.55, 9.65)
    ax2.set_ylim(0, 6.2)
    ax2.axis("off")

    ax2.text(5.0, 5.95, "Real-Time Closed-Loop AR Architecture",
             ha="center", va="center", fontsize=10.5, fontweight="bold", color=SLATE)

    nodes = [
        (1.0, 4.55, 8.0, 0.95, "1. Live Simulator Telemetry (10–60 Hz)", "Speed, Zone, Steering Curvature via UDP"),
        (1.0, 3.20, 8.0, 0.95, "2. Misperception Prediction Engine", "Estimates Expected Speed Gap from Phase 1 Model"),
        (1.0, 1.85, 8.0, 0.95, "3. Dynamic Peripheral Cue Controller", "Adjusts Peripheral Optical Flow Frequency & Contrast"),
        (1.0, 0.50, 8.0, 0.95, "4. VR Headset Overlay (OpenXR / SteamVR)", "Non-intrusive Subconscious Speed Self-Correction"),
    ]

    for idx, (x, y, w, h, title, sub) in enumerate(nodes):
        fill = "#EFF6FF" if idx in (1, 2) else LIGHT_BG
        edge = ACCENT_BLUE if idx in (1, 2) else NAVY
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.14",
                             facecolor=fill, edgecolor=edge, linewidth=1.4)
        ax2.add_patch(box)
        ax2.text(x + w / 2, y + h * 0.64, title, ha="center", va="center",
                 fontsize=9.3, fontweight="bold", color=NAVY)
        ax2.text(x + w / 2, y + h * 0.27, sub, ha="center", va="center",
                 fontsize=8.0, color=MUTED)
        if idx < len(nodes) - 1:
            arr = FancyArrowPatch((5.0, y - 0.03), (5.0, nodes[idx + 1][1] + h + 0.03),
                                  arrowstyle="-|>,head_length=5.5,head_width=3.5",
                                  color=NAVY, linewidth=1.5)
            ax2.add_patch(arr)

    # Clean curved feedback loop arrow on left edge using FancyArrowPatch
    fb_arr = FancyArrowPatch(
        (0.95, 0.98), (0.95, 5.02),
        connectionstyle="arc3,rad=-0.20",
        arrowstyle="-|>,head_length=6,head_width=3.8",
        color=ACCENT_TEAL, linewidth=1.6,
    )
    ax2.add_patch(fb_arr)
    ax2.text(0.05, 3.0, "Driver\nFeedback", ha="center", va="center", fontsize=8,
             fontweight="bold", color=ACCENT_TEAL, rotation=90)

    plt.tight_layout(pad=0.4)
    out = ASSETS / "ar_concept_diagram.png"
    fig.savefig(out, dpi=300, facecolor="white")
    plt.close(fig)
    print("Saved:", out)


if __name__ == "__main__":
    build_environment_collage()
    build_route_map()
    build_overview_diagram()
    build_pipeline_diagram()
    build_ar_concept_diagram()
