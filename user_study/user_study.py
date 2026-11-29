"""
User Study Testing Script: Predictive Modeling of Speed Misperception
======================================================================
Course: Tokyo Shuto Expressway C1 Loop (20.0 km)
Platform: BeamNG.drive (Native 10Hz UDP Telemetry on 127.0.0.1:64256)

Protocol:
1. Listens for the live 10Hz UDP telemetry stream from the participant's vehicle in BeamNG.drive.
2. Samples 10Hz synchronized telemetry:
   - Position (X, Y, Z)
   - Actual Speed (km/h derived from 3D velocity vector)
   - Target Speed (km/h)
   - Speed Gap (v_actual - v_target)
   - Driver Control Inputs (Throttle, Brake, Steering Angle)
3. Uses KDTree loaded from 'annotated_route.csv' to query the nearest course center-line point,
   logging 'Distance_km', 'environment_zone', and binary zone flags in real time.
4. Automatically detects the 20.0 km finish threshold to terminate cleanly and save
   'participant_<ID>_data.csv' and 'participant_<ID>_meta.json' in 'user_study/results/'.
"""

import os
import sys
import time
import math
import csv
import json
import socket
import struct
import argparse
import threading
import numpy as np
import pandas as pd
from scipy.spatial import KDTree

# Screen recorder dependencies
try:
    import cv2
    import mss
    HAS_SCREEN_RECORDER = True
except ImportError:
    HAS_SCREEN_RECORDER = False


# ==============================================================================
# SCREEN RECORDER THREAD (OPTIONAL)
# ==============================================================================

class ScreenRecorder:
    """Threaded screen capture recorder targeting the simulator monitor."""

    def __init__(self, filename='recording.mp4', fps=20.0, monitor_index=2):
        self.filename = filename
        self.fps = fps
        self.monitor_index = monitor_index
        self.recording = False
        self.thread = None

    def record(self):
        with mss.mss() as sct:
            if self.monitor_index < len(sct.monitors):
                monitor = sct.monitors[self.monitor_index]
            else:
                print(f"[Recorder] Monitor {self.monitor_index} not found. Defaulting to Monitor 1.")
                monitor = sct.monitors[1]

            fourcc = cv2.VideoWriter.fourcc(*'mp4v')
            out = cv2.VideoWriter(self.filename, fourcc, self.fps, (monitor['width'], monitor['height']))
            next_frame_time = time.time()

            while self.recording:
                img = sct.grab(monitor)
                frame = np.array(img)
                frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
                out.write(frame)

                next_frame_time += 1.0 / self.fps
                sleep_time = next_frame_time - time.time()
                if sleep_time > 0:
                    time.sleep(sleep_time)

            out.release()

    def start(self):
        self.recording = True
        self.thread = threading.Thread(target=self.record, daemon=True)
        self.thread.start()

    def stop(self):
        self.recording = False
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=3.0)


# ==============================================================================
# ROUTE MATCHER CLASS
# ==============================================================================

class RouteMatcher:
    """Pre-loads annotated_route.csv into a 2D KDTree for sub-millisecond spatial queries."""

    ZONE_COLUMNS = [
        'is_pre_test', 'is_urban_expressway', 'in_tunnel',
        'is_rural_expressway', 'is_bridge', 'is_urban_road'
    ]

    def __init__(self, route_csv_path=None):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        if route_csv_path is None or not os.path.exists(route_csv_path):
            candidates = [
                route_csv_path if route_csv_path else '',
                os.path.join(script_dir, '..', 'route_mapping', 'annotated_route.csv'),
                os.path.join(script_dir, 'annotated_route.csv'),
                os.path.join('route_mapping', 'annotated_route.csv'),
                'annotated_route.csv'
            ]
            found = False
            for c in candidates:
                if c and os.path.exists(c):
                    route_csv_path = os.path.abspath(c)
                    found = True
                    break
            if not found:
                raise FileNotFoundError(
                    f"Master route file '{route_csv_path}' not found.\n"
                    f"Please ensure 'route_mapping/annotated_route.csv' exists."
                )

        print(f"[RouteMatcher] Loading route lookup table: {route_csv_path}...")
        self.df = pd.read_csv(route_csv_path)

        # Validate essential columns
        required_cols = ['X', 'Y', 'Distance_km', 'environment_zone']
        for col in required_cols:
            if col not in self.df.columns:
                raise ValueError(f"Route file missing required column: '{col}'")

        # Ensure binary columns exist
        for col in self.ZONE_COLUMNS:
            if col not in self.df.columns:
                self.df[col] = 0

        self.coords_2d = self.df[['X', 'Y']].to_numpy()
        self.kdtree = KDTree(self.coords_2d)

        # Track course properties
        self.total_points = len(self.df)
        self.finish_distance_km = float(self.df['Distance_km'].max())
        self.finish_coord = (float(self.df.iloc[-1]['X']), float(self.df.iloc[-1]['Y']))

        print(f"[RouteMatcher] Ready! Loaded {self.total_points} centerline points.")
        print(f"[RouteMatcher] Course length: {self.finish_distance_km:.2f} km | Finish: X={self.finish_coord[0]:.1f}, Y={self.finish_coord[1]:.1f}")

    def query(self, x: float, y: float):
        """Finds nearest point on the route center-line. Returns (dist_to_route, row_dict)."""
        dist_to_route, idx = self.kdtree.query([x, y])
        row = self.df.iloc[idx]
        return dist_to_route, row


# ==============================================================================
# MAIN USER STUDY CONTROLLER
# ==============================================================================

def send_gauge_command(cmd: str, host: str = '127.0.0.1', port: int = 64257, repeats: int = 2):
    """Sends a lightweight UDP control command ('SHOW' / 'HIDE') to studyGaugeToggle.lua."""
    payload = cmd.strip().upper().encode('ascii')
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as ctrl_sock:
            for _ in range(repeats):
                ctrl_sock.sendto(payload, (host, port))
    except Exception:
        pass


def run_study(
    participant_id: str,
    condition: str = "baseline",
    target_speed_kmh: float = 80.0,
    target_profile: dict | None = None,
    output_dir: str | None = None,
    route_csv_path: str | None = None,
    beamng_dir: str = r"C:\Program Files (x86)\Steam\steamapps\common\BeamNG.drive",
    launch_game: bool = True,
    record_video: bool = False,
    monitor_index: int = 2,
    finish_dist_threshold_km: float = 19.995,
    countdown_sec: int = 5,
    auto_hide_gauges: bool = True,
    overwrite: bool = False
):
    """
    Executes the participant testing session:
    - Connects to BeamNG via native 10Hz UDP telemetry stream
    - 10Hz telemetry capture & KDTree spatial matching
    - Automatic Pre-Test gauge shutoff at ~0.77 km (when enabled)
    - Overwrite protection & condition tagging ('baseline' / 'ar')
    - Auto-stop on 20.00 km finish
    - Clean exit and data export to user_study/results/
    """

    script_dir = os.path.dirname(os.path.abspath(__file__))
    if output_dir is None:
        output_dir = os.path.join(script_dir, 'results')

    os.makedirs(output_dir, exist_ok=True)
    cond_clean = condition.strip().lower().replace(" ", "_") if condition else ""
    base_tag = f"participant_{participant_id}_{cond_clean}" if cond_clean else f"participant_{participant_id}"

    out_csv = os.path.join(output_dir, f"{base_tag}_data.csv")
    out_meta = os.path.join(output_dir, f"{base_tag}_meta.json")
    out_video = os.path.join(output_dir, f"{base_tag}_video.mp4")

    # Overwrite protection so existing participant recordings are never silently destroyed
    if os.path.exists(out_csv) and not overwrite:
        print(f"\n[Warning] Output file already exists: {out_csv}")
        try:
            choice = input("Overwrite existing file? [y]es / [r]ename with timestamp / [N]o (abort): ").strip().lower()
        except EOFError:
            choice = 'r'
        if choice == 'y':
            print("[Notice] Overwriting existing file as requested.")
        elif choice == 'r':
            ts_suffix = time.strftime("%Y%m%d_%H%M%S")
            base_tag = f"{base_tag}_{ts_suffix}"
            out_csv = os.path.join(output_dir, f"{base_tag}_data.csv")
            out_meta = os.path.join(output_dir, f"{base_tag}_meta.json")
            out_video = os.path.join(output_dir, f"{base_tag}_video.mp4")
            print(f"[Notice] Saving safely as: {out_csv}")
        else:
            print("[Aborted] Existing participant data preserved. Choose a different --participant-id or --condition.")
            return

    # 1. Initialize Route Matcher
    matcher = RouteMatcher(route_csv_path)

    PACKET_FORMAT = '<11f'
    PACKET_SIZE = struct.calcsize(PACKET_FORMAT)

    print("\n" + "="*70)
    print(f"  PARTICIPANT STUDY SESSION: {participant_id}  |  Condition: {cond_clean or 'default'}")
    print(f"  Target Speed: {target_speed_kmh:.1f} km/h (Constant baseline)" if not target_profile else "  Target Speed: Dynamic Zone Profile")
    print(f"  Output CSV: {out_csv}")
    print("="*70 + "\n")

    # Set up UDP socket listener for BeamNG telemetry
    telemetry_port = 64256
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        sock.bind(('127.0.0.1', telemetry_port))
    except Exception as e:
        print(f"[Error] Could not bind UDP socket on 127.0.0.1:{telemetry_port}: {e}")
        return

    sock.settimeout(1.0)
    video_recorder = None
    csv_file = None
    points_logged = 0
    max_dist_reached = 0.0
    auto_hide_triggered_km = None
    pre_test_exit_speed_kmh = None

    try:
        # Prompt experimenter / participant
        print("--- EXPERIMENT PREPARATION ---")
        print("1. Familiarization Phase: Let the participant drive the Bruckell Bastion for a few")
        print("   minutes in a practice location with gauges ON (press 'G' to toggle manually)")
        print("   to get used to the controls and calibrate what 80 km/h looks and feels like.")
        print("2. In BeamNG: Load Tokyo Expressway C1 with the Bruckell Bastion at the start line.")
        if auto_hide_gauges:
            print("3. Auto-Hide Active: Gauges will stay ON during Pre-Test (0.00-0.77 km) to anchor")
            print("   at 80 km/h, then automatically HIDE when entering the first test zone.")
        else:
            print("3. Manual Gauge Mode: Press 'G' to hide Speedometer & RPM needles before starting.")
        print("4. Ensure the camera is in Driver Cockpit POV at a normal driving angle.")
        print(f"\nWaiting for vehicle telemetry from BeamNG on port {telemetry_port}...")

        # Wait for vehicle telemetry stream from BeamNG
        connected = False
        while not connected:
            try:
                data, addr = sock.recvfrom(1024)
                if len(data) >= PACKET_SIZE:
                    connected = True
                    print(f"\n[BeamNG] Vehicle connected! Live 10Hz telemetry received from {addr[0]}.")
            except socket.timeout:
                pass

        # Ensure gauges are visible during Pre-Test (0.00-0.77 km) when auto-hide is enabled
        if auto_hide_gauges:
            send_gauge_command("SHOW", repeats=3)
            print("[Gauges] Pre-Test anchor active: Speedometer & RPM gauges ON (auto-hide at 0.77 km).")

        # Start Video Recorder if requested
        if record_video:
            if HAS_SCREEN_RECORDER:
                print(f"[Recorder] Starting video recording on monitor {monitor_index} -> {out_video}")
                video_recorder = ScreenRecorder(out_video, fps=20.0, monitor_index=monitor_index)
                video_recorder.start()
            else:
                print("[Warning] 'opencv-python' or 'mss' not installed. Video recording disabled.")

        # Countdown
        print(f"\n[Ready] Driver, prepare! Session starts in {countdown_sec} seconds...")
        for c in range(countdown_sec, 0, -1):
            print(f"Starting in {c}...", end="\r", flush=True)
            time.sleep(1.0)
        print("\n>>> GO! Maintain the target speed using your natural perception. <<<\n")

        # Prepare CSV Writer
        csv_headers = [
            'timestamp', 'x', 'y', 'z',
            'speed_kmh', 'target_speed_kmh', 'speed_gap_kmh',
            'throttle', 'brake', 'steering',
            'Distance_km', 'environment_zone',
            'gauges_visible',
            'is_pre_test', 'is_urban_expressway', 'in_tunnel',
            'is_rural_expressway', 'is_bridge', 'is_urban_road'
        ]

        csv_file = open(out_csv, 'w', newline='')
        writer = csv.writer(csv_file)
        writer.writerow(csv_headers)

        start_time = time.time()
        max_dist_reached = 0.0
        points_logged = 0
        finish_triggered = False
        gauges_hidden_triggered = False
        gauges_visible_flag = 1 if auto_hide_gauges else 0

        # Drain any stale packets before starting telemetry loop
        sock.settimeout(0.01)
        while True:
            try:
                sock.recvfrom(1024)
            except Exception:
                break
        sock.settimeout(0.5)

        # Telemetry Loop (10 Hz Synchronized from BeamNG stream)
        while not finish_triggered:
            try:
                data, _ = sock.recvfrom(1024)
                if len(data) < PACKET_SIZE:
                    continue
            except socket.timeout:
                continue

            sim_time, pos_x, pos_y, pos_z, vel_x, vel_y, vel_z, speed_kmh, throttle_val, brake_val, steering_val = struct.unpack(
                PACKET_FORMAT, data[:PACKET_SIZE]
            )

            actual_speed_kmh = round(float(speed_kmh), 2)
            throttle_val = round(float(throttle_val), 3)
            brake_val = round(float(brake_val), 3)
            steering_val = round(float(steering_val), 3)
            pos = [float(pos_x), float(pos_y), float(pos_z)]

            # Spatial matching via KDTree
            _, matched = matcher.query(pos[0], pos[1])
            dist_km = round(float(matched['Distance_km']), 4)
            env_zone = str(matched['environment_zone'])
            max_dist_reached = max(max_dist_reached, dist_km)

            # Automatic gauge shutoff right when exiting Pre-Test (~0.77 km)
            if auto_hide_gauges and not gauges_hidden_triggered:
                if int(matched.get('is_pre_test', 0)) == 0 and dist_km >= 0.50:
                    send_gauge_command("HIDE", repeats=3)
                    gauges_hidden_triggered = True
                    gauges_visible_flag = 0
                    auto_hide_triggered_km = dist_km
                    pre_test_exit_speed_kmh = actual_speed_kmh
                    print(
                        f"\n[Gauges] Exited Pre-Test at {dist_km:.2f} km ({env_zone}) | "
                        f"Anchor speed: {actual_speed_kmh:.1f} km/h -> Speedometer & RPM gauges HIDDEN."
                    )

            # Determine Target Speed
            if target_profile and env_zone in target_profile:
                target_v = float(target_profile[env_zone])
            else:
                target_v = float(target_speed_kmh)

            speed_gap_kmh = round(actual_speed_kmh - target_v, 2)
            current_elapsed = round(time.time() - start_time, 2)

            # Write row to CSV
            row_data = [
                current_elapsed,
                round(pos[0], 3), round(pos[1], 3), round(pos[2], 3),
                actual_speed_kmh, target_v, speed_gap_kmh,
                throttle_val, brake_val, steering_val,
                dist_km, env_zone,
                gauges_visible_flag,
                int(matched.get('is_pre_test', 0)),
                int(matched.get('is_urban_expressway', 0)),
                int(matched.get('in_tunnel', 0)),
                int(matched.get('is_rural_expressway', 0)),
                int(matched.get('is_bridge', 0)),
                int(matched.get('is_urban_road', 0))
            ]
            writer.writerow(row_data)
            csv_file.flush()
            points_logged += 1

            # Format live dashboard indicator
            if speed_gap_kmh > 3.0:
                gap_tag = f"\033[91m[OVER  +{speed_gap_kmh:4.1f}]\033[0m"
            elif speed_gap_kmh < -3.0:
                gap_tag = f"\033[94m[UNDER {speed_gap_kmh:4.1f}]\033[0m"
            else:
                gap_tag = f"\033[92m[ON-TGT {speed_gap_kmh:+4.1f}]\033[0m"

            sys.stdout.write(
                f"\r[{current_elapsed:6.1f}s | {dist_km:5.2f}/20.0 km] "
                f"Zone: {env_zone:<16} | "
                f"v: {actual_speed_kmh:5.1f} km/h (tgt:{target_v:4.0f}) {gap_tag} | "
                f"Thr: {int(throttle_val*100):2d}% Brk: {int(brake_val*100):2d}% Str: {steering_val:+5.1f}"
            )
            sys.stdout.flush()

            # FINISH THRESHOLD DETECTION
            dist_to_finish = math.hypot(pos[0] - matcher.finish_coord[0], pos[1] - matcher.finish_coord[1])
            if dist_km >= finish_dist_threshold_km or (max_dist_reached >= 19.95 and dist_to_finish < 8.0):
                finish_triggered = True
                completed_dist = 20.00 if max_dist_reached >= 19.95 else round(max_dist_reached, 2)
                print("\n\n" + "*"*70)
                print(f"  >>> FINISH LINE REACHED AT {completed_dist:.2f} KM! STUDY COMPLETED <<<")
                print("*"*70)
                if auto_hide_gauges:
                    send_gauge_command("SHOW", repeats=3)
                    print("[Gauges] Study complete -> Speedometer & RPM gauges restored.")
                try:
                    import winsound
                    winsound.Beep(1200, 600)
                except Exception:
                    pass
                break

    except KeyboardInterrupt:
        print("\n\n[Study] Session manually terminated by experimenter (Ctrl+C).")
    finally:
        # Close UDP socket
        try:
            sock.close()
        except Exception:
            pass

        # Close CSV
        if csv_file is not None:
            try:
                csv_file.close()
            except Exception:
                pass

        # Stop video recording
        if video_recorder:
            print("[Recorder] Finalizing video recording...")
            video_recorder.stop()

        # Save session metadata
        completed_dist = 20.00 if max_dist_reached >= 19.95 else round(max_dist_reached, 3)
        meta = {
            "participant_id": participant_id,
            "condition": cond_clean or "default",
            "session_time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "target_speed_kmh": target_speed_kmh,
            "target_profile": target_profile,
            "auto_hide_gauges": auto_hide_gauges,
            "auto_hide_triggered_km": auto_hide_triggered_km,
            "pre_test_exit_speed_kmh": pre_test_exit_speed_kmh,
            "points_logged": points_logged,
            "course_distance_logged_km": completed_dist,
            "data_file": out_csv,
            "video_file": out_video if record_video else None
        }
        with open(out_meta, 'w') as mf:
            json.dump(meta, mf, indent=4)

        print(f"\n[Complete] Session data saved successfully:")
        print(f"  - Telemetry CSV: {out_csv} ({points_logged} points)")
        print(f"  - Session Meta:  {out_meta}")
        if record_video:
            print(f"  - Screen Video:  {out_video}")
        print(f"\nTo analyze all sessions (individual + averaged), run:\n  python analyze_participant.py\n")


# ==============================================================================
# CLI ENTRY POINT
# ==============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="BeamNG User Study Runner: Predictive Modeling of Speed Misperception",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument(
        '-p', '--participant-id',
        type=str,
        default=None,
        help="Unique identifier for the participant (e.g., 'P01', 'pilot_01')"
    )
    parser.add_argument(
        '-s', '--target-speed',
        type=float,
        default=80.0,
        help="Baseline target speed in km/h for the participant"
    )
    parser.add_argument(
        '--target-profile',
        type=str,
        default=None,
        help="Optional path to JSON file specifying zone-specific target speeds"
    )
    script_dir = os.path.dirname(os.path.abspath(__file__))
    default_results_dir = os.path.join(script_dir, 'results')
    parser.add_argument(
        '-o', '--output-dir',
        type=str,
        default=default_results_dir,
        help="Directory where CSV telemetry and video recordings will be saved (default: user_study/results)"
    )
    parser.add_argument(
        '--route-csv',
        type=str,
        default=None,
        help="Path to master annotated route CSV (default: auto-detected in route_mapping/)"
    )
    parser.add_argument(
        '--beamng-dir',
        type=str,
        default=r"C:\Program Files (x86)\Steam\steamapps\common\BeamNG.drive",
        help="BeamNG.drive installation path"
    )
    parser.add_argument(
        '--no-launch',
        action='store_true',
        help="Connect to an existing running BeamNG instance"
    )
    parser.add_argument(
        '--record-video',
        action='store_true',
        help="Enable simultaneous screen recording of the participant lap"
    )
    parser.add_argument(
        '--monitor',
        type=int,
        default=2,
        help="Monitor index to record if screen recording is enabled (default 2, external monitor)"
    )
    parser.add_argument(
        '--finish-dist',
        type=float,
        default=19.995,
        help="Distance threshold in km to trigger automatic lap completion"
    )
    parser.add_argument(
        '--countdown',
        type=int,
        default=5,
        help="Countdown seconds before recording starts"
    )
    parser.add_argument(
        '-c', '--condition',
        type=str,
        default='baseline',
        help="Experimental condition tag appended to filenames (e.g., 'baseline', 'ar')"
    )
    parser.add_argument(
        '--overwrite',
        action='store_true',
        help="Allow overwriting existing output files without confirmation prompt"
    )
    parser.add_argument(
        '--no-auto-hide',
        action='store_true',
        help="Disable automatic gauge shutoff at the end of Pre-Test (use manual 'G' key instead)"
    )

    args = parser.parse_args()

    # Prompt interactively if participant ID is omitted
    pid = args.participant_id
    if not pid:
        try:
            pid = input("Enter Participant ID (e.g. P01): ").strip()
        except EOFError:
            pid = "P01"
        if not pid:
            pid = f"P_{int(time.time())}"

    # Load zone-specific target speeds if provided
    profile = None
    if args.target_profile:
        if os.path.exists(args.target_profile):
            with open(args.target_profile, 'r') as f:
                profile = json.load(f)
            print(f"[Config] Loaded zone target profile: {profile}")
        else:
            print(f"[Warning] Target profile JSON '{args.target_profile}' not found. Using constant {args.target_speed} km/h.")

    run_study(
        participant_id=pid,
        condition=args.condition,
        target_speed_kmh=args.target_speed,
        target_profile=profile,
        output_dir=args.output_dir,
        route_csv_path=args.route_csv,
        beamng_dir=args.beamng_dir,
        launch_game=not args.no_launch,
        record_video=args.record_video,
        monitor_index=args.monitor,
        finish_dist_threshold_km=args.finish_dist,
        countdown_sec=args.countdown,
        auto_hide_gauges=not args.no_auto_hide,
        overwrite=args.overwrite
    )


if __name__ == '__main__':
    main()
