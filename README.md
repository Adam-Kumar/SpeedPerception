# Predictive Modeling of Speed Misperception and Mitigation Utilizing Dynamic AR Peripheral Cues

Investigating human speed misperception across varied road environments, slopes, and curvature without a speedometer, and evaluating subconscious mitigation using constantly present Augmented Reality (AR) peripheral visual cues in VR.

---

## 1. Research Overview

* **Objective:**
  1. **Phase 1 (Current Focus — Baseline Data Collection):** Quantify how distinct road environments (tunnels, elevated bridges, high-density urban corridors, and open rural expressways), road elevation/slopes, and curvature (steering angle demand) distort human perception of vehicle speed without a speedometer ($v_{\mathrm{actual}} - v_{\mathrm{target}}$).
  2. **Phase 2 (AR Mitigation & Evaluation):** Add constantly present AR peripheral visual cues inside a VR headset, re-run participants on the **same 20.0 km Tokyo C1 course**, and directly compare baseline vs. AR-assisted Speed Gap to measure improvement.
* **Simulation Platform:** BeamNG.drive (v0.3x – v0.40+) streaming 10Hz telemetry via a native UDP protocol extension (`lua/vehicle/protocols/userStudy.lua`) on `127.0.0.1:64256`.
* **Standardized Study Vehicle:** **Bruckell Bastion** equipped with a real-time in-cabin gauge controller (`vehicles/bastion/lua/controller/studyGaugeToggle.lua`) supporting:
  * **Automatic Pre-Test Shutoff (UDP `127.0.0.1:64257`):** Keeps gauges **ON** during the `Pre-Test` launch (`0.00 – 0.77 km`) so every participant anchors cleanly at `80.0 km/h`, then automatically hides the 3D speedometer needle, 3D RPM tachometer needle, and center LCD digital speed readout upon entering the first test zone (`Urban Expressway` at `0.77 km`), restoring them at the `20.0 km` finish line.
  * **Manual Toggle (`G` Key):** Press **`G`** in-game at any time to manually show/hide the speedometer needle, RPM needle, and digital speed readout without reloading the vehicle.
* **Track:** Tokyo Shuto Expressway C1 Loop (20.0 km course cutoff; `96.6 m` vertical relief; slopes from `-3.93°` downhill to `+2.89°` uphill), fitted with custom barriers, environmental backdrops, and an overhead finish line at 20.0 km.
* **Target Baseline Speed:** Constant 80.0 km/h (or zone-specific speed profiles).
* **Preparation & Speed Calibration Protocol:** Prior to the 20.0 km Tokyo C1 trial, participants complete a brief familiarization drive (3–5 minutes in a separate practice location) with the Bruckell Bastion's gauges **ON** to acclimate to the controls and calibrate what **80 km/h** looks and feels like.

### Environmental Zones (Tokyo C1 Loop)
| Zone | Course Time Range | Distance Range | Visual & Road Characteristics |
| :--- | :---: | :---: | :--- |
| **Pre-Test** | 0 – 25s | 0.00 – 0.77 km | Launch & `80 km/h` anchor zone (gauges ON, auto-hide at exit) |
| **Urban Expressway** | 25–40s, 82–93s, 145–190s, 282–320s | Intermittent segments | Elevated concrete structures, balanced peripheral cues |
| **Tunnel** | 40–82s, 93–145s | 1.57–3.70 km, 4.16–6.25 km | Constrained cross-section, repetitive lighting, deep descents (`-1.9°`) |
| **Rural Expressway** | 190 – 255s | 8.70 – 12.28 km | Open factory backdrops, foliage, steady straightaways |
| **Bridge** | 255–282s, 320–356s | 12.28–13.76 km, 15.62–17.44 km | Open horizons, water crossings, highest crest (`+96.6 m`, `+2.6°`) |
| **Urban Road** | 356s to end (20.0 km) | 17.44 – 20.00 km | Surface street density, sharp steering curves, steepest ramp (`-3.9°`) |

---

## 2. Directory Structure & File Inventory

```text
Research/
├── README.md                              # Project documentation & operational workflow
├── AGENT_STATE.md                         # AI agent state & technical handoff document
├── install_beamng_mods.py                 # One-click sync script for BeamNG user folder
│
├── levels/c1/                             # Custom BeamNG level assets & barriers for Tokyo C1
├── lua/vehicle/protocols/                 # Native 10Hz UDP telemetry protocol (userStudy.lua)
├── vehicles/bastion/                      # Bruckell Bastion live gauge hider ('G' key + UDP auto-hide)
│   ├── bastion_interior.jbeam             # Hooks studyGaugeToggle controller & study_hide_gauges electrics
│   ├── input_actions.json                 # Registers 'toggle_study_gauges' vehicle action
│   ├── inputmaps/keyboard.json            # Binds 'G' key to toggle gauges ON/OFF in real time
│   ├── lua/controller/
│   │   └── studyGaugeToggle.lua           # Toggles 3D Speedo & RPM needles + listens on UDP :64257
│   └── gauges_screen/
│       └── gauge_standard.js              # Dynamically hides/shows center LCD digital speed readout
│
├── route_mapping/                         # Track mapping, static map, & elevation/slope analysis
│   ├── mapping_lap.py                     # 10Hz centerline telemetry & video recorder script
│   ├── mapping_lap.csv                    # Raw ground-truth trajectory position log (X, Y, Z)
│   ├── mapping_lap_video_fixed.mp4        # Real-time duration reference video (git-ignored)
│   ├── annotate_route.py                  # Distance calc, 20 km cutoff, zone tagging, & static/interactive map
│   ├── annotated_route.csv                # Master spatial lookup table (4,410 points with zone flags)
│   ├── route_map_static.png               # High-res static 2D map with labeled sections & km markers
│   ├── elevation_profile.py               # Road elevation & uphill/downhill slope angle (°) mapper
│   ├── elevation_profile.csv              # Uniform 5 m spatial elevation & slope lookup table (4,000 pts)
│   └── elevation_slope_profile.png        # 2-panel 0–20 km elevation & slope angle profile (zone-shaded)
│
├── presentation/                          # Research presentation assets, PPTX, & speaker scripts
│
└── user_study/                            # Participant experimental testing & analysis
    ├── user_study.py                      # Live 10Hz UDP study runner, auto-hide gauges, & 20 km auto-finish
    ├── analyze_participant.py             # Multi-participant & individual 5-plot analysis pipeline
    ├── results/                           # Participant 10Hz telemetry CSVs & session metadata JSONs
    │   ├── participant_<ID>_data.csv
    │   └── participant_<ID>_meta.json
    └── analysis_outputs/                  # Generated visualization subfolders
        ├── individual/                    # Individual 5-plot suites per participant (individual_<ID>_*.png)
        └── averaged/                      # Spatially-averaged cohort 5-plot suite (averaged_*.png)
```

---

## 3. Step-by-Step Experiment Workflow

### Step 0: Sync BeamNG Study Mods (New Machine Setup)
After cloning or pulling the repository on any Windows PC:
```powershell
python install_beamng_mods.py
```
This copies `levels/`, `vehicles/`, and `lua/` into `%LOCALAPPDATA%\BeamNG\BeamNG.drive\current\` and enables `"protocols_others_enabled": true` in `settings/settings.json`.

### Step 1: Route Mapping & Elevation Analysis *(Completed — Regenerable Anytime)*
```powershell
# Regenerate annotated_route.csv and static labeled map (route_map_static.png):
python route_mapping/annotate_route.py --no-show   # omit --no-show to open the interactive map GUI

# Regenerate elevation_profile.csv and 20 km elevation & slope profile (elevation_slope_profile.png):
python route_mapping/elevation_profile.py
```

### Step 2: Running a Participant Session
1. **Preparation & Familiarization Phase (3–5 minutes):**
   * Launch BeamNG.drive and spawn the **Bruckell Bastion** in a separate practice location (gauges default to **ON** on spawn).
   * Let the participant drive around for a few minutes to get comfortable with controls and observe what **80 km/h** looks and feels like from Driver Cockpit POV.
2. **Test Setup:**
   * Load **Tokyo Expressway C1** with the **Bruckell Bastion** at the starting grid line in **Driver Cockpit POV**.
3. **Run Study Runner:**
   ```powershell
   cd user_study

   # Basic run (prompts for Participant ID; defaults to --condition baseline; auto-hides gauges at ~0.77 km):
   python user_study.py

   # Explicit run for Baseline vs. Phase 2 AR condition (prevents overwriting existing files):
   python user_study.py --participant-id P01 --condition baseline --target-speed 80.0
   python user_study.py --participant-id P01 --condition ar --target-speed 80.0

   # Optional: Disable automatic Pre-Test gauge shutoff (manual 'G' key control):
   python user_study.py --participant-id P01 --no-auto-hide

   # Optional: Enable simultaneous screen recording on Monitor 2:
   python user_study.py --participant-id P01 --record-video --monitor 2
   ```
4. The script automatically:
   * Checks for existing output files and prompts before overwriting (or auto-renames with timestamp).
   * Connects to the vehicle's native 10Hz UDP telemetry stream (`:64256`).
   * Keeps gauges **ON** during `Pre-Test` (`0.00 – 0.77 km`), then sends UDP `"HIDE"` (`:64257`) right upon entering `Urban Expressway` (`0.77 km`) to silently hide the speedometer needle, RPM needle, and digital readout (recording `gauges_visible` per sample and `pre_test_exit_speed_kmh` in metadata).
   * Logs 10Hz telemetry (`timestamp, x, y, z, speed_kmh, target_speed_kmh, speed_gap_kmh, throttle, brake, steering, Distance_km, environment_zone, gauges_visible` + zone flags).
   * Auto-detects the `20.0 km` finish line, restores gauges, sounds a completion alert, and saves `participant_<ID>_<condition>_data.csv` and `participant_<ID>_<condition>_meta.json` into `user_study/results/`.

### Step 3: Analyzing Participant Data
```powershell
cd user_study

# Automatically analyzes all participant files in results/ (generates both individual and averaged 5-plot suites):
python analyze_participant.py

# Filter by experimental condition (e.g., analyze Baseline vs. AR cohorts separately):
python analyze_participant.py --condition baseline
python analyze_participant.py --condition ar

# Or analyze a single specific participant file:
python analyze_participant.py -f results/participant_P01_baseline_data.csv
```
The analysis pipeline outputs:
* **Terminal Summary Tables & Correlations:** Individual and cohort-averaged tables showing per-zone metrics plus an **`OVERALL (Blind)`** aggregate row excluding `Pre-Test`, followed by **Road Slope (`°`) vs. Speed Gap** (Pearson $r$, Spearman $\rho$, and Uphill/Flat/Downhill means from `elevation_profile.csv`) and **|Steering| (`°`) vs. Speed Gap** (Straight vs. Curved means).
* **Individual Participant Figures (`user_study/analysis_outputs/individual/`):**
  1. `individual_<ID>_longitudinal_speed_profile.png` — 20.0 km speed trajectory vs. target speed with zone shading.
  2. `individual_<ID>_longitudinal_throttle_profile.png` — 20.0 km driver throttle input (0–100%) with zone shading.
  3. `individual_<ID>_longitudinal_brake_profile.png` — 20.0 km driver brake input (0–100%) with zone shading and red event fill.
  4. `individual_<ID>_longitudinal_steering_profile.png` — 20.0 km driver steering angle (°) with 0° neutral line and zone shading.
  5. `individual_<ID>_speed_gap_by_zone_boxplot.png` — Speed Gap boxplots across all 6 environmental zones.
* **Averaged Cohort Figures (`user_study/analysis_outputs/averaged/`):**
  1. `averaged_longitudinal_speed_profile.png`
  2. `averaged_longitudinal_throttle_profile.png`
  3. `averaged_longitudinal_brake_profile.png`
  4. `averaged_longitudinal_steering_profile.png`
  5. `averaged_speed_gap_by_zone_boxplot.png`
