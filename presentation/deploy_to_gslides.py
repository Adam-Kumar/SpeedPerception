"""
Populate the linked Ritsumeikan Google Slides template (1qwRNDPHPfH5-jFe2WOtuV5YQt5orJaKMTFuhKdNiD6k)
using gslides CLI batch operations + local image uploads, preserving the template and Agenda structure.
"""
import json
import shutil
import subprocess
from pathlib import Path
from PIL import Image

GSLIDES_BIN = shutil.which("gslides") or "gslides"

PRES_ID = "1qwRNDPHPfH5-jFe2WOtuV5YQt5orJaKMTFuhKdNiD6k"
REPO = Path(r"c:\Users\xadam\OneDrive\Documents\Research")
ASSETS = REPO / "presentation" / "assets"
PLOTS = REPO / "user_study" / "analysis_outputs" / "individual"
SCRATCH = Path(r"C:\Users\xadam\.gemini\antigravity\brain\bfbfc440-e7f9-47c5-ba8a-8981bb4b8e7e\scratch")
BATCH_JSON = SCRATCH / "gslides_batch.json"
THUMB_DIR = SCRATCH / "gslides_final_thumbs"
THUMB_DIR.mkdir(parents=True, exist_ok=True)

# Ritsumeikan palette (minimalist, clean, no excessive colors)
CRIMSON = "#9E1B22"
CRIMSON_SOFT = "#FDF2F2"
CHARCOAL = "#111827"
BODY_TEXT = "#1F2937"
MUTED = "#4B5563"
LIGHT_BG = "#F8F9FA"
BORDER_BAR = "#D1D5DB"
FONT = "Arial"

NOTES = {
    "p1": (
        "[0:00 - 0:15 | ~15 sec]\n"
        "Hello everyone. Today I am presenting our research on human speed misperception "
        "in driving simulation and our plan to mitigate it using peripheral AR visual cues."
    ),
    "p2": (
        "[0:15 - 0:30 | ~15 sec]\n"
        "Here is today's agenda. I will begin with a quick project overview and our proposed method, "
        "then show our current simulator and data pipeline progress—including speed, throttle, and "
        "steering analysis—followed by our future AR work, limitations, and a short summary."
    ),
    "g3d8373312f7_0_1": (
        "[0:30 - 1:05 | ~35 sec]\n"
        "When drivers travel without checking a speedometer, their perceived speed often drifts "
        "depending on surrounding road geometry. Enclosed tunnels, open bridges, rural highways, "
        "and dense urban streets each shift peripheral optical flow differently, causing unintentional "
        "speeding or slowing.\n\n"
        "We quantify this error with the Speed Gap: actual vehicle speed minus a target speed of 80 km/h. "
        "Our goal is to measure baseline speed misperception on a standardized route, add constantly "
        "present AR peripheral cues in VR, and re-test on the same map to see whether speed perception improves."
    ),
    "SLIDE_4": (
        "[1:05 - 1:40 | ~35 sec]\n"
        "Our experimental protocol uses a direct within-subjects comparison across four stages. "
        "First, participants complete a three-to-five-minute preparation drive on a separate practice road "
        "with gauges visible, so they get used to the controls and learn what 80 km/h looks and feels like.\n\n"
        "Second, they drive our 20-kilometer Tokyo C1 test course in a blind cockpit with both speedometer "
        "and RPM needles hidden to capture baseline Speed Gap. Third, they repeat the exact same 20-kilometer "
        "map with constantly present AR peripheral cues enabled. Finally, we compare Speed Gap, throttle, "
        "and steering behavior before and after."
    ),
    "SLIDE_5": (
        "[1:40 - 2:10 | ~30 sec]\n"
        "Looking at our progress so far: we customized and mapped a 20-kilometer route on the Tokyo Shuto "
        "Expressway C1 in BeamNG.drive. On the left are actual simulator views of our core environments—"
        "tunnel, bridge, rural expressway, and urban road—and on the right is our ground-truth 2D course map "
        "with over 4,400 annotated centerline points across six zones.\n\n"
        "We standardized on the Bruckell Bastion and built a live in-game toggle on the G key, which "
        "instantly hides or shows the 3D speedometer needle, RPM needle, and center digital speed readout "
        "without reloading."
    ),
    "SLIDE_6": (
        "[2:10 - 2:35 | ~25 sec]\n"
        "To automate trials and post-processing, we built a native 10-hertz UDP telemetry pipeline inside "
        "BeamNG.drive. Our Python runner receives live vehicle position, speed, throttle, brake, and steering "
        "angle, snaps the vehicle to the route in under a millisecond via a 2D KDTree, and automatically "
        "terminates at the 20-kilometer finish line.\n\n"
        "All participant logs feed into an automated analysis suite that generates individual and "
        "cohort-averaged figures."
    ),
    "SLIDE_7": (
        "[2:35 - 3:00 | ~25 sec]\n"
        "Here are sample outputs from a pilot validation run verifying our speed analysis pipeline. "
        "On the left is the 20-kilometer longitudinal speed profile against the dashed 80 km/h target line, "
        "shaded by environmental zone.\n\n"
        "On the right is the zone-by-zone Speed Gap boxplot, separating over-speeding above zero from "
        "under-speeding below zero so we can immediately pinpoint which road environments cause the largest drift."
    ),
    "SLIDE_8": (
        "[3:00 - 3:25 | ~25 sec]\n"
        "Alongside speed, our pipeline plots the driver's longitudinal throttle input from 0 to 100 percent "
        "across the entire 20-kilometer course.\n\n"
        "Tracking throttle modulation helps us distinguish steady cruising behavior from corrective surges "
        "or hesitation—especially at zone transitions like entering tunnels or exiting bridges onto surface streets."
    ),
    "SLIDE_9": (
        "[3:25 - 3:50 | ~25 sec]\n"
        "We also log and visualize steering wheel angle in degrees relative to neutral across the full route.\n\n"
        "This lets us compare straight high-speed expressway sections—where steering stays close to zero—"
        "against curved segments and urban roads with frequent steering demand, helping us check whether "
        "road curvature correlates with perceived speed drift."
    ),
    "SLIDE_10": (
        "[3:50 - 4:25 | ~35 sec]\n"
        "For our future work, our plan follows three clear steps. First, we will collect initial baseline "
        "speed misperception data from participants on the Tokyo C1 map with no AR cues.\n\n"
        "Second, we will add constantly present AR peripheral cues inside a VR headset—as illustrated on "
        "the left, keeping the central road view completely clear while providing a steady peripheral visual "
        "speed reference along the left and right edges. Third, we will re-measure speed misperception on "
        "the exact same 20-kilometer map with these AR cues active to evaluate whether speed control improves."
    ),
    "SLIDE_11": (
        "[4:25 - 4:45 | ~20 sec]\n"
        "There are four main limitations to note. First, simulator driving lacks physical vestibular and "
        "G-force cues, increasing reliance on visual feedback. Second, testing on the same 20-kilometer "
        "course before and after AR can introduce route-learning effects, which we plan to address through "
        "counterbalancing or washout spacing.\n\n"
        "Third, the track has no AI traffic, isolating road geometry from traffic pacing. Fourth, testing "
        "is standardized to one vehicle and an 80 km/h baseline."
    ),
    "SLIDE_12": (
        "[4:45 - 5:00 | ~15 sec]\n"
        "To summarize: our 20-kilometer mapped Tokyo C1 course, Bruckell Bastion live gauge toggle, and "
        "10-hertz speed, throttle, and steering analysis pipeline are complete. Next, we will collect "
        "baseline misperception data, add constantly present AR peripheral cues in VR, and evaluate "
        "improvement on the same map. Thank you—I am happy to take any questions."
    ),
}


def title_op(slide, text):
    return {
        "op": "add-textbox",
        "slide": slide,
        "text": text,
        "x": 48,
        "y": 63,
        "width": 864,
        "height": 40,
        "font_size": 24,
        "bold": True,
        "color": CHARCOAL,
        "font_family": FONT,
    }


def card_ops(slide, x, y, w, h, heading, body, accent_color=CRIMSON, bg=LIGHT_BG,
             head_size=13, body_size=11.5, line_spacing=135):
    return [
        {
            "op": "add-shape",
            "slide": slide,
            "shape_type": "RECTANGLE",
            "x": x,
            "y": y,
            "width": w,
            "height": h,
            "background_color": bg,
        },
        {
            "op": "add-shape",
            "slide": slide,
            "shape_type": "RECTANGLE",
            "x": x,
            "y": y,
            "width": 4,
            "height": h,
            "background_color": accent_color,
        },
        {
            "op": "add-textbox",
            "slide": slide,
            "text": heading,
            "x": x + 14,
            "y": y + 8,
            "width": w - 22,
            "height": 22,
            "font_size": head_size,
            "bold": True,
            "color": CHARCOAL,
            "font_family": FONT,
        },
        {
            "op": "add-textbox",
            "slide": slide,
            "text": body,
            "x": x + 14,
            "y": y + 31,
            "width": w - 22,
            "height": h - 38,
            "font_size": body_size,
            "color": BODY_TEXT,
            "font_family": FONT,
            "line_spacing": line_spacing,
        },
    ]


def fit_box(img_path, x, y, max_w, max_h):
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    box_ratio = max_w / max_h
    if ratio > box_ratio:
        w = max_w
        h = max_w / ratio
        fx = x
        fy = y + (max_h - h) / 2.0
    else:
        h = max_h
        w = max_h * ratio
        fx = x + (max_w - w) / 2.0
        fy = y
    return round(fx, 1), round(fy, 1), round(w, 1), round(h, 1)


def build_batch():
    ops = []

    # Duplicate the empty Ritsumeikan template slide (g3d8373312f7_0_1, layout p16)
    # in reverse order BEFORE adding content to it, so slides land in exact order:
    # p1 (1), p2 (2), g3d8373312f7_0_1 (3), SLIDE_4 (4) ... SLIDE_12 (12).
    for num in range(12, 3, -1):
        ops.append({
            "op": "duplicate-slide",
            "slide": "g3d8373312f7_0_1",
            "id": f"SLIDE_{num}",
        })

    # Speaker notes for existing Slides 1 & 2 (do NOT modify template content!)
    ops.append({"op": "set-notes", "slide": "p1", "text": NOTES["p1"]})
    ops.append({"op": "set-notes", "slide": "p2", "text": NOTES["p2"]})

    # =========================================================================
    # SLIDE 3 (existing blank slide g3d8373312f7_0_1): PROJECT OVERVIEW
    # =========================================================================
    s3 = "g3d8373312f7_0_1"
    ops.append(title_op(s3, "Project Overview"))
    ops.extend(card_ops(s3, 44, 130, 280, 68, "Problem", "Speed perception drifts without gauges", CRIMSON, LIGHT_BG, 13, 12))
    ops.extend(card_ops(s3, 44, 210, 280, 68, "Mechanism", "Road geometry alters optical flow", CHARCOAL, LIGHT_BG, 13, 12))
    ops.extend(card_ops(s3, 44, 290, 280, 76, "Goal", "Measure bias, add constant AR cues,\nre-test on the same map", CRIMSON, LIGHT_BG, 13, 11.5, 125))
    ops.extend(card_ops(s3, 44, 382, 280, 82, "CORE METRIC", "Speed Gap = v_actual − v_target\nTarget baseline: 80.0 km/h", CRIMSON, CRIMSON_SOFT, 10.5, 12.5, 135))
    ops.append({"op": "set-notes", "slide": s3, "text": NOTES[s3]})

    # =========================================================================
    # SLIDE 4: PROPOSED METHOD
    # =========================================================================
    s4 = "SLIDE_4"
    ops.append(title_op(s4, "Proposed Method"))
    # Bottom 3 compact cards under gslides_method.png (which goes y=126..364)
    ops.extend(card_ops(s4, 42, 386, 278, 76, "Standardized Vehicle", "Bruckell Bastion · Driver Cockpit POV", CHARCOAL, LIGHT_BG, 12.5, 11.5))
    ops.extend(card_ops(s4, 341, 386, 278, 76, "Target Baseline", "Constant 80.0 km/h across 6 zones", CRIMSON, CRIMSON_SOFT, 12.5, 11.5))
    ops.extend(card_ops(s4, 640, 386, 278, 76, "Within-Subjects Metric", "Speed Gap, Throttle & Steering (No AR vs. AR)", CHARCOAL, LIGHT_BG, 12.5, 11.5))
    ops.append({"op": "set-notes", "slide": s4, "text": NOTES[s4]})

    # =========================================================================
    # SLIDE 5: CURRENT PROGRESS — COURSE & VEHICLE SETUP
    # =========================================================================
    s5 = "SLIDE_5"
    ops.append(title_op(s5, "Current Progress: Course & Vehicle Setup"))
    # Bottom single crisp summary bar under env_collage.png + route_map.png
    ops.append({
        "op": "add-shape", "slide": s5, "shape_type": "RECTANGLE",
        "x": 42, "y": 426, "width": 876, "height": 42, "background_color": LIGHT_BG,
    })
    ops.append({
        "op": "add-shape", "slide": s5, "shape_type": "RECTANGLE",
        "x": 42, "y": 426, "width": 4, "height": 42, "background_color": CRIMSON,
    })
    ops.append({
        "op": "add-textbox", "slide": s5,
        "text": "20.0 km Tokyo C1 (6 Zones · 4,410 Reference Points)   |   Bruckell Bastion: Live 'G'-Key Toggle (Speedo + RPM + LCD)",
        "x": 56, "y": 432, "width": 852, "height": 30,
        "font_size": 12, "bold": True, "color": BODY_TEXT, "font_family": FONT,
        "content_alignment": "MIDDLE",
    })
    ops.append({"op": "set-notes", "slide": s5, "text": NOTES[s5]})

    # =========================================================================
    # SLIDE 6: CURRENT PROGRESS — TELEMETRY PIPELINE
    # =========================================================================
    s6 = "SLIDE_6"
    ops.append(title_op(s6, "Current Progress: Telemetry Pipeline"))
    # 3 clean vertical summary cards below gslides_pipeline.png (y=130..255)
    ops.extend(card_ops(
        s6, 42, 276, 278, 184, "Spatial & Speed Telemetry",
        "• 10 Hz native UDP stream\n• 3D scalar speed (km/h)\n• 2D KDTree route snapping\n• Auto-stop at 20.0 km finish",
        CHARCOAL, LIGHT_BG, 13, 12, 150
    ))
    ops.extend(card_ops(
        s6, 341, 276, 278, 184, "Driver Control Inputs",
        "• Throttle input (0–100%)\n• Brake input (0–100%)\n• Steering wheel angle (°)\n• Straight vs. curve demand",
        CRIMSON, LIGHT_BG, 13, 12, 150
    ))
    ops.extend(card_ops(
        s6, 640, 276, 278, 184, "Automated Outputs",
        "• Individual 4-plot suite\n• Cohort-averaged profiles\n• Per-zone summary tables\n• 1-click multi-PC sync",
        CHARCOAL, LIGHT_BG, 13, 12, 150
    ))
    ops.append({"op": "set-notes", "slide": s6, "text": NOTES[s6]})

    # =========================================================================
    # SLIDE 7: CURRENT PROGRESS — SPEED & ZONE GAP ANALYSIS
    # =========================================================================
    s7 = "SLIDE_7"
    ops.append(title_op(s7, "Current Progress: Speed & Zone Gap Analysis"))
    ops.append({
        "op": "add-textbox", "slide": s7, "text": "20.0 km Longitudinal Speed Profile (Pilot Run: Test1)",
        "x": 42, "y": 124, "width": 490, "height": 22, "font_size": 12, "bold": True, "color": BODY_TEXT, "font_family": FONT,
    })
    ops.append({
        "op": "add-textbox", "slide": s7, "text": "Speed Gap by Environmental Zone",
        "x": 546, "y": 124, "width": 372, "height": 22, "font_size": 12, "bold": True, "color": BODY_TEXT, "font_family": FONT,
    })
    ops.append({
        "op": "add-shape", "slide": s7, "shape_type": "RECTANGLE",
        "x": 42, "y": 426, "width": 876, "height": 42, "background_color": LIGHT_BG,
    })
    ops.append({
        "op": "add-shape", "slide": s7, "shape_type": "RECTANGLE",
        "x": 42, "y": 426, "width": 4, "height": 42, "background_color": CRIMSON,
    })
    ops.append({
        "op": "add-textbox", "slide": s7,
        "text": "Pilot validation confirms end-to-end logging: compares actual speed to 80 km/h target and isolates drift per zone.",
        "x": 56, "y": 432, "width": 852, "height": 30,
        "font_size": 11.5, "color": BODY_TEXT, "font_family": FONT, "content_alignment": "MIDDLE",
    })
    ops.append({"op": "set-notes", "slide": s7, "text": NOTES[s7]})

    # =========================================================================
    # SLIDE 8: CURRENT PROGRESS — THROTTLE PROFILE
    # =========================================================================
    s8 = "SLIDE_8"
    ops.append(title_op(s8, "Current Progress: Throttle Profile"))
    # Full-width throttle plot at y=126..406 (840 x 280 pt), plus 2 crisp takeaway cards below
    ops.extend(card_ops(s8, 42, 414, 428, 56, "Pedal Modulation", "Captures throttle stability vs. corrective surges (0–100%)", CHARCOAL, LIGHT_BG, 11.5, 11, 115))
    ops.extend(card_ops(s8, 490, 414, 428, 56, "Zone Transitions", "Highlights behavioral shifts entering tunnels, bridges & streets", CRIMSON, LIGHT_BG, 11.5, 11, 115))
    ops.append({"op": "set-notes", "slide": s8, "text": NOTES[s8]})

    # =========================================================================
    # SLIDE 9: CURRENT PROGRESS — STEERING ANGLE PROFILE
    # =========================================================================
    s9 = "SLIDE_9"
    ops.append(title_op(s9, "Current Progress: Steering Angle Profile"))
    # Full-width steering plot at y=122..406 (775 x 284 pt), plus 2 crisp takeaway cards below
    ops.extend(card_ops(s9, 42, 414, 428, 56, "Straight vs. Curved Roads", "Contrasts near-0° expressways with high-angle urban turns", CHARCOAL, LIGHT_BG, 11.5, 11, 115))
    ops.extend(card_ops(s9, 490, 414, 428, 56, "Curvature & Speed Drift", "Enables testing correlation between steering demand & Speed Gap", CRIMSON, LIGHT_BG, 11.5, 11, 115))
    ops.append({"op": "set-notes", "slide": s9, "text": NOTES[s9]})

    # =========================================================================
    # SLIDE 10: FUTURE WORK — CONSTANT AR PERIPHERAL CUES (NO PREDICTIVE MODEL)
    # =========================================================================
    s10 = "SLIDE_10"
    ops.append(title_op(s10, "Future Work: AR Peripheral Cue Implementation"))
    # 3 crisp design cards below gslides_ar_future.png (y=124..398)
    ops.extend(card_ops(s10, 42, 408, 278, 60, "Always-On Peripheral Cues", "Constantly present motion reference in VR", CRIMSON, CRIMSON_SOFT, 12, 11))
    ops.extend(card_ops(s10, 341, 408, 278, 60, "Zero Central Occlusion", "Keeps forward road view completely clear", CHARCOAL, LIGHT_BG, 12, 11))
    ops.extend(card_ops(s10, 640, 408, 278, 60, "Same-Map Evaluation", "Direct Baseline vs. AR Speed Gap comparison", CHARCOAL, LIGHT_BG, 12, 11))
    ops.append({"op": "set-notes", "slide": s10, "text": NOTES[s10]})

    # =========================================================================
    # SLIDE 11: LIMITATIONS
    # =========================================================================
    s11 = "SLIDE_11"
    ops.append(title_op(s11, "Limitations"))
    ops.extend(card_ops(
        s11, 48, 138, 416, 146, "1. Simulator Fidelity",
        "• No physical vestibular or G-force cues\n• Stronger reliance on visual & audio motion",
        CRIMSON, LIGHT_BG, 14, 12.5, 155
    ))
    ops.extend(card_ops(
        s11, 496, 138, 416, 146, "2. Route Familiarity Effects",
        "• Repeating the same 20.0 km map before/after AR\n• Mitigated via counterbalancing or washout spacing",
        CHARCOAL, LIGHT_BG, 14, 12.5, 155
    ))
    ops.extend(card_ops(
        s11, 48, 308, 416, 146, "3. Absence of Traffic",
        "• Controlled empty-road environment\n• Excludes speed pacing from surrounding vehicles",
        CHARCOAL, LIGHT_BG, 14, 12.5, 155
    ))
    ops.extend(card_ops(
        s11, 496, 308, 416, 146, "4. Single Vehicle & Speed Target",
        "• Standardized to Bruckell Bastion\n• Fixed 80.0 km/h target baseline",
        CRIMSON, LIGHT_BG, 14, 12.5, 155
    ))
    ops.append({"op": "set-notes", "slide": s11, "text": NOTES[s11]})

    # =========================================================================
    # SLIDE 12: SUMMARY
    # =========================================================================
    s12 = "SLIDE_12"
    ops.append(title_op(s12, "Summary"))
    ops.extend(card_ops(
        s12, 48, 136, 864, 82, "Completed Foundation",
        "20.0 km mapped Tokyo C1 (6 zones)  ·  Bruckell Bastion 'G'-key gauge toggle  ·  10 Hz speed, throttle & steering pipeline",
        CHARCOAL, LIGHT_BG, 14, 12.5, 140
    ))
    ops.extend(card_ops(
        s12, 48, 236, 864, 82, "Immediate Next Steps",
        "Collect baseline blind-driving data on Tokyo C1  →  Implement constantly present AR peripheral cues in VR",
        CRIMSON, CRIMSON_SOFT, 14, 12.5, 140
    ))
    ops.extend(card_ops(
        s12, 48, 336, 864, 82, "Final Evaluation Goal",
        "Re-measure misperception on the same 20.0 km map with AR cues active and quantify Speed Gap reduction",
        CHARCOAL, LIGHT_BG, 14, 12.5, 140
    ))
    ops.append({
        "op": "add-textbox", "slide": s12, "text": "Thank you — Questions?",
        "x": 48, "y": 432, "width": 864, "height": 34,
        "font_size": 16, "bold": True, "color": CRIMSON, "font_family": FONT, "alignment": "center",
    })
    ops.append({"op": "set-notes", "slide": s12, "text": NOTES[s12]})

    BATCH_JSON.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    print(f"Wrote {len(ops)} batch ops to {BATCH_JSON}")


def run_cmd(cmd):
    if cmd[0] == "gslides":
        cmd = [GSLIDES_BIN] + cmd[1:]
    print(">>>", " ".join(str(c) for c in cmd), flush=True)
    res = subprocess.run(cmd, capture_output=True, text=True, shell=False)
    if res.returncode != 0:
        print("STDOUT:", res.stdout)
        print("STDERR:", res.stderr)
        raise RuntimeError(f"Command failed ({res.returncode}): {cmd}")
    return res.stdout


def main():
    build_batch()

    # 1. Execute batch to create all slides, text, cards, and speaker notes
    out = run_cmd(["gslides", "mutate", "batch", PRES_ID, "-f", str(BATCH_JSON), "--json"])
    resp = json.loads(out)
    resolved = resp.get("resolved_ids", {})
    print("Resolved slide IDs:", json.dumps(resolved, indent=2))

    slide_map = {
        "p1": "p1",
        "p2": "p2",
        "g3d8373312f7_0_1": "g3d8373312f7_0_1",
        **resolved,
    }

    # 2. Insert all diagrams & workspace plots at exact aspect-ratio-fitted coordinates
    images_spec = [
        # (slide_key, file_path, box_x, box_y, box_w, box_h)
        ("g3d8373312f7_0_1", ASSETS / "gslides_overview.png", 342, 126, 578, 342),
        ("SLIDE_4", ASSETS / "gslides_method.png", 38, 126, 884, 244),
        ("SLIDE_5", ASSETS / "env_collage.png", 38, 122, 518, 294),
        ("SLIDE_5", ASSETS / "route_map.png", 568, 122, 352, 294),
        ("SLIDE_6", ASSETS / "gslides_pipeline.png", 38, 130, 884, 130),
        ("SLIDE_7", PLOTS / "individual_Test1_longitudinal_speed_profile.png", 38, 150, 496, 266),
        ("SLIDE_7", PLOTS / "individual_Test1_speed_gap_by_zone_boxplot.png", 544, 150, 376, 266),
        ("SLIDE_8", PLOTS / "individual_Test1_longitudinal_throttle_profile.png", 42, 122, 876, 282),
        ("SLIDE_9", PLOTS / "individual_Test1_longitudinal_steering_profile.png", 42, 122, 876, 282),
        ("SLIDE_10", ASSETS / "gslides_ar_future.png", 38, 122, 884, 276),
    ]

    for skey, img_path, bx, by, bw, bh in images_spec:
        sid = slide_map[skey]
        fx, fy, fw, fh = fit_box(img_path, bx, by, bw, bh)
        run_cmd([
            "gslides", "mutate", "insert-image-from-file", PRES_ID,
            "--slide", sid,
            "--file", str(img_path),
            "--x", str(fx),
            "--y", str(fy),
            "--width", str(fw),
            "--height", str(fh),
        ])

    # 3. Export thumbnails of all 12 slides for visual verification
    order = [
        ("01", "p1"), ("02", "p2"), ("03", "g3d8373312f7_0_1"),
        ("04", "SLIDE_4"), ("05", "SLIDE_5"), ("06", "SLIDE_6"),
        ("07", "SLIDE_7"), ("08", "SLIDE_8"), ("09", "SLIDE_9"),
        ("10", "SLIDE_10"), ("11", "SLIDE_11"), ("12", "SLIDE_12"),
    ]
    for num, skey in order:
        sid = slide_map[skey]
        out_png = THUMB_DIR / f"slide_{num}.png"
        run_cmd(["gslides", "readonly", "export-thumbnail", PRES_ID, str(out_png), "--slide", sid])

    # Save slide_map for any follow-up tweaks
    (SCRATCH / "gslides_slide_map.json").write_text(json.dumps(slide_map, indent=2), encoding="utf-8")
    print("ALL 12 SLIDES POPULATED AND EXPORTED!")


if __name__ == "__main__":
    main()
