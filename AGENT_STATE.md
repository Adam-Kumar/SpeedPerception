# AGENT STATE & HANDOFF SPECIFICATION

> **Note for AI Agents:** Read this document first when starting a session or resuming work on any environment/device. It contains the active ground truth of the system, completed milestones, technical contracts, file layout, and immediate next actions. Keep this document updated after completing significant milestones.

---

## 1. Project Identity & Research Context

* **Project Title:** Predictive Modeling of Speed Misperception and Mitigation Utilizing Dynamic AR Peripheral Cues
* **Domain:** Perceptual Psychology, Human Factors, Driving Simulation, Augmented Reality (AR) in Virtual Reality (VR).
* **Research Plan (Updated):**
  * **Phase 1 (Active Focus — Baseline Misperception Study):** Collect baseline blind-driving telemetry on the 20.0 km Tokyo C1 course across 6 road environments (tunnels, elevated bridges, rural open areas, dense urban streets) to quantify the "Speed Gap" ($v_{\mathrm{actual}} - v_{\mathrm{target}}$) and examine relationships with road environment, elevation/slope angles, throttle/brake inputs, and steering curvature.
  * **Phase 2 (Upcoming — Constant AR Peripheral Cues & Evaluation):** Implement **constantly present** AR peripheral visual cues inside a VR headset (no ML predictive model required), re-test participants on the **exact same 20.0 km Tokyo C1 map**, and directly compare baseline vs. AR-assisted Speed Gap to evaluate improvement.

---

## 1.1 GitHub Remote Repository
* **Remote URL:** `https://github.com/Adam-Kumar/SpeedPerception.git`
* **Default Branch:** `main`
* **New Machine Setup:**
  ```powershell
  git clone https://github.com/Adam-Kumar/SpeedPerception.git
  cd SpeedPerception
  python install_beamng_mods.py
  ```
* **Note on Large Media:** `route_mapping/mapping_lap_video_fixed.mp4` (2.7 GB) is excluded from git via `.gitignore` due to GitHub's 100 MB per-file upload limit.

---

## 2. Directory Structure

```text
Research/
├── README.md                              # Human-facing project guide & workflow
├── AGENT_STATE.md                         # Agent state & technical handoff document
├── install_beamng_mods.py                 # 1-click installer syncing levels/, vehicles/, lua/ to BeamNG
│
├── levels/c1/                             # Custom BeamNG level configuration & assets for Tokyo C1
├── lua/vehicle/protocols/                 # Native 10Hz UDP telemetry protocol (userStudy.lua)
├── vehicles/bastion/                      # Bruckell Bastion live gauge toggle ('G' key + UDP :64257)
│   ├── bastion_interior.jbeam             # Hooks studyGaugeToggle controller & study_hide_gauges electrics
│   ├── input_actions.json                 # Registers 'toggle_study_gauges' vehicle action
│   ├── inputmaps/keyboard.json            # Binds 'G' key to toggle gauges ON/OFF in real time
│   ├── lua/controller/
│   │   └── studyGaugeToggle.lua           # Toggles 3D Speedo & RPM needles + listens on UDP :64257
│   └── gauges_screen/
│       └── gauge_standard.js              # Dynamically hides/shows center LCD digital speed readout
│
├── route_mapping/                         # Track mapping, static labeled map, & elevation/slope profile
│   ├── mapping_lap.py                     # Centerline logging & video recorder
│   ├── mapping_lap.csv                    # Raw ground-truth trajectory position log
│   ├── mapping_lap_video_fixed.mp4        # Real-time duration reference video (git-ignored)
│   ├── annotate_route.py                  # Distance calc, 20 km cutoff, zone tagging, static + interactive map
│   ├── annotated_route.csv                # Master spatial lookup table (4,410 points)
│   ├── route_map_static.png               # High-res static 2D map with labeled sections & 2.5 km ticks
│   ├── elevation_profile.py               # Savitzky-Golay elevation & uphill/downhill slope angle (°) mapper
│   ├── elevation_profile.csv              # Uniform 5 m elevation & slope lookup table (4,000 points)
│   └── elevation_slope_profile.png        # 2-panel 0–20 km elevation & slope profile (zone-shaded)
│
├── presentation/                          # PPTX deck, Google Slides assets, & 5-minute speaker script
│
└── user_study/                            # Participant experimental testing & analysis
    ├── user_study.py                      # Live 10Hz UDP runner, auto Pre-Test gauge shutoff, 20 km auto-finish
    ├── analyze_participant.py             # Multi-participant & individual 5-plot analysis pipeline
    ├── results/                           # Participant 10Hz telemetry CSVs & session metadata JSONs
    │   ├── participant_<ID>_data.csv
    │   └── participant_<ID>_meta.json
    └── analysis_outputs/                  # Generated visualization subfolders
        ├── individual/                    # Individual 5-plot suites (individual_<ID>_*.png)
        └── averaged/                      # Spatially-averaged cohort 5-plot suite (averaged_*.png)
```

---

## 3. Environment & Simulation Specs

* **Host OS:** Windows (PowerShell)
* **Python Runtime:** Python 3.11+
* **Core Libraries:** `pandas`, `numpy`, `scipy` (KDTree, Savitzky-Golay filter), `matplotlib`, `mss`, `cv2`
* **Simulator:** BeamNG.drive (v0.3x – v0.40+ Steam edition)
* **Default Game Directory:** `C:\Program Files (x86)\Steam\steamapps\common\BeamNG.drive`
* **UDP Ports:**
  * `127.0.0.1:64256` (BeamNG → Python): 10Hz telemetry stream via `lua/vehicle/protocols/userStudy.lua` (11-float `<11f` packet: `time, pos(3), vel(3), speed_kmh, throttle, brake, steering`).
  * `127.0.0.1:64257` (Python → BeamNG): Gauge visibility commands (`"SHOW"`, `"HIDE"`, `"TOGGLE"`) received by `vehicles/bastion/lua/controller/studyGaugeToggle.lua`.
* **Active Track:** Tokyo Shuto Expressway C1 Loop (20.00 km; Start: $X=3819.65, Y=-5113.19$ | Finish: $X=-8782.59, Y=-16208.17$; Vertical relief: `96.6 m`; Slopes: `-3.93°` to `+2.89°`).
* **Standardized Vehicle:** Bruckell Bastion (`bastion`).
* **Target Baseline Speed:** 80.0 km/h baseline.

---

## 4. Data Contracts & Schemas

### A. Master Spatial Reference: `route_mapping/annotated_route.csv` (4,410 rows)
* `Timestamp`, `X`, `Y`, `Z`, `Distance_km` (0.0000 to 19.9985 km)
* `is_pre_test`, `is_urban_expressway`, `in_tunnel`, `is_rural_expressway`, `is_bridge`, `is_urban_road`
* `environment_zone`: `Pre-Test`, `Urban Expressway`, `Tunnel`, `Rural Expressway`, `Bridge`, `Urban Road`

### B. Elevation & Slope Lookup Table: `route_mapping/elevation_profile.csv` (4,000 rows, uniform 5 m grid)
* `Distance_km`, `X`, `Y`, `Elevation_raw_m`, `Elevation_m` (100 m Savitzky-Golay smoothed), `Relative_Elevation_m`, `Slope_deg` (`+` uphill / `-` downhill), `Grade_pct`, `Slope_Class` (`Uphill` / `Flat` / `Downhill`), `environment_zone`

### C. Participant Telemetry Log: `user_study/results/participant_<ID>_<condition>_data.csv`
1. `timestamp`, `x`, `y`, `z`
2. `speed_kmh` ($\sqrt{v_x^2 + v_y^2 + v_z^2} \times 3.6$), `target_speed_kmh`, `speed_gap_kmh`
3. `throttle` (0.0–1.0), `brake` (0.0–1.0), `steering` (degrees)
4. `Distance_km`, `environment_zone`, `gauges_visible` (`1` during Pre-Test, `0` during blind driving), and 6 one-hot binary zone flags

---

## 5. Completed Milestones

- [x] **Centerline Mapping & Annotation (`route_mapping/`):**
  - Recorded 10Hz trajectory (`mapping_lap.csv`) & synchronized reference video.
  - Annotated 6 zones clipped at 20.0 km (`annotated_route.csv`).
  - Added static labeled 2D course map export (`route_map_static.png`) in `annotate_route.py` (with `--no-show` flag for headless export alongside the interactive map).
  - Created `elevation_profile.py` generating `elevation_profile.csv` and the 2-panel `elevation_slope_profile.png` visualizing relative elevation and uphill/downhill slope angles (`°`) in the same 0–20 km zone-shaded format as the speed profile.
- [x] **Standardized Vehicle & Automatic Pre-Test Gauge Shutoff (`vehicles/bastion/` + `user_study/user_study.py`):**
  - Standardized study vehicle: **Bruckell Bastion** (`bastion`), synced via `install_beamng_mods.py`.
  - `studyGaugeToggle.lua` defaults to gauges **ON** on spawn, supports manual **`G`** key toggle at any time, and listens on UDP `127.0.0.1:64257` for silent `"SHOW"` / `"HIDE"` commands.
  - `user_study.py` supports `--condition` (`baseline`/`ar`), overwrite protection (`--overwrite` or auto-rename), logs `gauges_visible` per sample plus `pre_test_exit_speed_kmh` in metadata, keeps gauges **ON** during `Pre-Test` (`0.00 – 0.77 km`), automatically sends `"HIDE"` upon exiting `Pre-Test` (`is_pre_test == 0` and `Distance_km >= 0.50`), and restores gauges (`"SHOW"`) at the `20.0 km` finish line (`--no-auto-hide` flag available for manual control).
- [x] **Multi-Participant & Individual 5-Plot Analysis Pipeline (`user_study/analyze_participant.py`):**
  - Supports `--condition` filtering (`baseline` / `ar`), prints an **`OVERALL (Blind)`** aggregate row excluding `Pre-Test`, and automatically computes **Road Slope (`°`) vs. Speed Gap** (from `elevation_profile.csv`) and **|Steering| (`°`) vs. Speed Gap** Pearson/Spearman correlations and grade/curvature breakdowns.
  - Generates 5 figures per individual participant (`analysis_outputs/individual/`) and 5 spatially-averaged cohort figures (`analysis_outputs/averaged/`):
    1. `longitudinal_speed_profile.png`
    2. `longitudinal_throttle_profile.png`
    3. `longitudinal_brake_profile.png` (new — shows braking % with red area highlight + `% Brk` summary column)
    4. `longitudinal_steering_profile.png`
    5. `speed_gap_by_zone_boxplot.png`
- [x] **Presentation Materials (`presentation/`):**
  - Updated 12-slide Ritsumeikan Google Slides deck (`1qwRNDPHPfH5-jFe2WOtuV5YQt5orJaKMTFuhKdNiD6k`) and 5-minute speaker script (`gslides_speaker_script_5min.md`).

---

## 6. Immediate Next Tasks

1. **Conduct Baseline User Study Sessions:**
   - Run participants on Tokyo C1 (`python user_study/user_study.py --participant-id <PID> --target-speed 80.0`).
   - Run `python user_study/analyze_participant.py` to update all 5 individual and averaged plots, and compare against `route_mapping/elevation_slope_profile.png`.
2. **Phase 2 — Implement Constantly Present AR Peripheral Cues in VR:**
   - Add always-on peripheral visual cues in VR and re-test participants on the same 20.0 km Tokyo C1 map to measure Speed Gap improvement vs. baseline.

---

## 7. Critical Technical Rules for AI Agents

* **Keep KDTree 2D:** Querying 2D $(X, Y)$ is sufficient because Tokyo C1 centerline points have no self-overlaps within 30 meters.
* **Velocity Calculation:** Always compute magnitude $\sqrt{v_x^2 + v_y^2 + v_z^2} \times 3.6$ for true scalar speed in km/h.
* **Master Zone Color Palette:** Maintain strict palette consistency across all visual tools:
  * `Pre-Test`: `#6c757d` (dimgray)
  * `Urban Expressway`: `#00d2d3` (cyan)
  * `Tunnel`: `#0984e3` (dodgerblue)
  * `Rural Expressway`: `#2ed573` (limegreen)
  * `Bridge`: `#e056fd` (magenta)
  * `Urban Road`: `#f1c40f` (gold)
