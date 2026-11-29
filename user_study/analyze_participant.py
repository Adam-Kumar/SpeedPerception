"""
Automated Analysis Pipeline: Predictive Modeling of Speed Misperception
========================================================================
Project: Predictive Modeling of Speed Misperception and Mitigation Utilizing Dynamic AR Peripheral Cues
Focus: Phase 1 — Problem Identification & Baseline Telemetry Collection

Capabilities:
1. Automatically discovers all participant telemetry CSVs in 'user_study/results/'.
2. Generates Individual Participant Visualizations in 'user_study/analysis_outputs/individual/':
   - individual_<ID>_longitudinal_speed_profile.png
   - individual_<ID>_longitudinal_throttle_profile.png
   - individual_<ID>_longitudinal_brake_profile.png
   - individual_<ID>_longitudinal_steering_profile.png
   - individual_<ID>_speed_gap_by_zone_boxplot.png
3. Computes Spatially-Aligned Multi-Participant Averages along the 20.0 km route and generates
   Averaged Cohort Visualizations in 'user_study/analysis_outputs/averaged/':
   - averaged_longitudinal_speed_profile.png
   - averaged_longitudinal_throttle_profile.png
   - averaged_longitudinal_brake_profile.png
   - averaged_longitudinal_steering_profile.png
   - averaged_speed_gap_by_zone_boxplot.png
"""

import os
import sys
import glob
import math
import argparse
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from scipy.stats import pearsonr, spearmanr

# Master color palette consistent with route annotation
ZONE_COLORS = {
    'Pre-Test': '#6c757d',          # dimgray / muted gray
    'Urban Expressway': '#00d2d3',  # cyan / vibrant teal
    'Tunnel': '#0984e3',            # dodgerblue / deep blue
    'Rural Expressway': '#2ed573',  # limegreen / foliage green
    'Bridge': '#e056fd',            # magenta / purple
    'Urban Road': '#f1c40f',        # gold / amber
    'Unlabeled': '#ffffff'
}

ZONE_ORDER = [
    'Pre-Test',
    'Urban Expressway',
    'Tunnel',
    'Rural Expressway',
    'Bridge',
    'Urban Road'
]


# ==============================================================================
# 1. METRIC EXTRACTION & SPATIAL AVERAGING
# ==============================================================================

def compute_zone_metrics(df: pd.DataFrame, participant_id: str = "Unknown") -> pd.DataFrame:
    """Computes speed gap and steering metrics across environmental zones for console summary."""
    records = []
    required = ['speed_kmh', 'target_speed_kmh', 'speed_gap_kmh', 'environment_zone']
    for col in required:
        if col not in df.columns:
            raise ValueError(f"Telemetry missing required column: '{col}'")

    grouped = df.groupby('environment_zone')

    for zone, group in grouped:
        n_samples = len(group)
        if n_samples == 0:
            continue

        speed = np.asarray(group['speed_kmh'], dtype=float)
        target = np.asarray(group['target_speed_kmh'], dtype=float)
        gap = np.asarray(group['speed_gap_kmh'], dtype=float)
        steering = np.asarray(group['steering'], dtype=float) if 'steering' in group.columns else np.zeros_like(speed)
        brake = np.asarray(group['brake'], dtype=float) if 'brake' in group.columns else np.zeros_like(speed)

        mean_gap = float(np.mean(gap))
        std_gap = float(np.std(gap))
        rmse = float(np.sqrt(np.mean(gap**2)))

        mean_speed = float(np.mean(speed))
        mean_target = float(np.mean(target))
        mean_abs_steer = float(np.mean(np.abs(steering)))
        pct_braking = float(np.mean(brake > 0.05) * 100.0)

        under_pct = float(np.mean(gap < -5.0) * 100.0)
        over_pct = float(np.mean(gap > 5.0) * 100.0)
        ontarget_pct = float(np.mean(np.abs(gap) <= 5.0) * 100.0)

        if mean_gap < -5.0:
            bias = "Under-Speeding"
        elif mean_gap > 5.0:
            bias = "Over-Speeding"
        else:
            bias = "Calibrated (On-Target)"

        records.append({
            'participant_id': participant_id,
            'zone': zone,
            'samples': n_samples,
            'actual_speed_mean': mean_speed,
            'target_speed_mean': mean_target,
            'speed_gap_mean': mean_gap,
            'speed_gap_std': std_gap,
            'rmse_kmh': rmse,
            'mean_abs_steering_deg': mean_abs_steer,
            'pct_braking': pct_braking,
            'pct_underspeed_5kmh': under_pct,
            'pct_ontarget_5kmh': ontarget_pct,
            'pct_overspeed_5kmh': over_pct,
            'dominant_bias': bias
        })

    summary_df = pd.DataFrame(records)
    if not summary_df.empty:
        summary_df['zone_order'] = summary_df['zone'].apply(lambda z: ZONE_ORDER.index(z) if z in ZONE_ORDER else 99)
        summary_df = summary_df.sort_values('zone_order').drop(columns=['zone_order']).reset_index(drop=True)

        # Append aggregate OVERALL (Blind) row excluding Pre-Test
        blind_df = df[df['environment_zone'] != 'Pre-Test']
        if not blind_df.empty:
            b_speed = np.asarray(blind_df['speed_kmh'], dtype=float)
            b_target = np.asarray(blind_df['target_speed_kmh'], dtype=float)
            b_gap = np.asarray(blind_df['speed_gap_kmh'], dtype=float)
            b_steer = np.asarray(blind_df['steering'], dtype=float) if 'steering' in blind_df.columns else np.zeros_like(b_speed)
            b_brake = np.asarray(blind_df['brake'], dtype=float) if 'brake' in blind_df.columns else np.zeros_like(b_speed)

            b_mean_gap = float(np.mean(b_gap))
            b_bias = "Under-Speeding" if b_mean_gap < -5.0 else ("Over-Speeding" if b_mean_gap > 5.0 else "Calibrated (On-Target)")
            overall_row = pd.DataFrame([{
                'participant_id': participant_id,
                'zone': 'OVERALL (Blind)',
                'samples': len(blind_df),
                'actual_speed_mean': float(np.mean(b_speed)),
                'target_speed_mean': float(np.mean(b_target)),
                'speed_gap_mean': b_mean_gap,
                'speed_gap_std': float(np.std(b_gap)),
                'rmse_kmh': float(np.sqrt(np.mean(b_gap**2))),
                'mean_abs_steering_deg': float(np.mean(np.abs(b_steer))),
                'pct_braking': float(np.mean(b_brake > 0.05) * 100.0),
                'pct_underspeed_5kmh': float(np.mean(b_gap < -5.0) * 100.0),
                'pct_ontarget_5kmh': float(np.mean(np.abs(b_gap) <= 5.0) * 100.0),
                'pct_overspeed_5kmh': float(np.mean(b_gap > 5.0) * 100.0),
                'dominant_bias': b_bias
            }])
            summary_df = pd.concat([summary_df, overall_row], ignore_index=True)

    return summary_df


def load_elevation_lookup() -> tuple | None:
    """Auto-loads route_mapping/elevation_profile.csv for Slope vs. Speed Gap correlation."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(script_dir, '..', 'route_mapping', 'elevation_profile.csv'),
        os.path.join('route_mapping', 'elevation_profile.csv'),
        'elevation_profile.csv'
    ]
    for path in candidates:
        if os.path.exists(path):
            edf = pd.read_csv(path).sort_values('Distance_km')
            if 'Distance_km' in edf.columns and 'Slope_deg' in edf.columns:
                return (
                    np.asarray(edf['Distance_km'], dtype=float),
                    np.asarray(edf['Slope_deg'], dtype=float)
                )
    return None


def print_correlation_summary(df: pd.DataFrame, elev_lookup: tuple | None):
    """Computes and prints Slope (°) and |Steering| (°) correlations with Speed Gap on blind-driving samples."""
    blind_df = df[df['environment_zone'] != 'Pre-Test']
    if len(blind_df) < 10:
        return

    gap = np.asarray(blind_df['speed_gap_kmh'], dtype=float)
    dist = np.asarray(blind_df['Distance_km'], dtype=float)
    steer_abs = np.abs(np.asarray(blind_df['steering'], dtype=float)) if 'steering' in blind_df.columns else None

    print("  [Perceptual Correlations — Blind Driving Only (0.77–20.0 km, excluding Pre-Test)]")

    # 1. Road Slope (°) vs. Speed Gap (km/h)
    if elev_lookup is not None and np.std(gap) > 1e-6:
        e_dist, e_slope = elev_lookup
        slopes = np.interp(dist, e_dist, e_slope)
        if np.std(slopes) > 1e-6:
            r_p, p_p = pearsonr(slopes, gap)
            r_s, p_s = spearmanr(slopes, gap)
            up_mask = slopes > 0.5
            fl_mask = np.abs(slopes) <= 0.5
            dn_mask = slopes < -0.5
            up_gap = f"{np.mean(gap[up_mask]):+.1f}" if np.any(up_mask) else "N/A"
            fl_gap = f"{np.mean(gap[fl_mask]):+.1f}" if np.any(fl_mask) else "N/A"
            dn_gap = f"{np.mean(gap[dn_mask]):+.1f}" if np.any(dn_mask) else "N/A"
            print(
                f"    • Road Slope (°) vs. Speed Gap:   Pearson r = {r_p:+.3f} (p={p_p:.2e}) | "
                f"Spearman ρ = {r_s:+.3f} (p={p_s:.2e})"
            )
            print(
                f"      Mean Speed Gap by Grade:        Uphill (>+0.5°): {up_gap} km/h | "
                f"Flat (±0.5°): {fl_gap} km/h | Downhill (<-0.5°): {dn_gap} km/h"
            )

    # 2. |Steering Angle| (°) vs. Speed Gap (km/h)
    if steer_abs is not None and np.std(steer_abs) > 1e-6 and np.std(gap) > 1e-6:
        r_p, p_p = pearsonr(steer_abs, gap)
        r_s, p_s = spearmanr(steer_abs, gap)
        str_mask = steer_abs < 3.0
        crv_mask = steer_abs >= 3.0
        str_gap = f"{np.mean(gap[str_mask]):+.1f}" if np.any(str_mask) else "N/A"
        crv_gap = f"{np.mean(gap[crv_mask]):+.1f}" if np.any(crv_mask) else "N/A"
        print(
            f"    • |Steering| (°) vs. Speed Gap:   Pearson r = {r_p:+.3f} (p={p_p:.2e}) | "
            f"Spearman ρ = {r_s:+.3f} (p={p_s:.2e})"
        )
        print(
            f"      Mean Speed Gap by Curvature:    Straight (<3°): {str_gap} km/h | "
            f"Curved (≥3°): {crv_gap} km/h"
        )
    print()


def build_spatially_averaged_dataframe(all_dfs: list) -> pd.DataFrame:
    """
    Aligns multiple participant runs onto a common 20.0 km spatial distance grid (step = 0.005 km / 5m)
    and computes the point-by-point average across participants for speed, target speed, throttle,
    and steering angle.
    """
    if len(all_dfs) == 1:
        return all_dfs[0].copy()

    # Determine common distance grid (0.00 to max distance at 5-meter resolution)
    max_dist = max(float(df['Distance_km'].max()) for df in all_dfs)
    grid_dist = np.linspace(0.0, max_dist, int(max_dist / 0.005) + 1)

    interp_speeds = []
    interp_targets = []
    interp_throttles = []
    interp_brakes = []
    interp_steerings = []

    for df in all_dfs:
        # Sort by distance and collapse duplicate distance snaps within the single run
        df_copy = df.copy()
        if 'brake' not in df_copy.columns:
            df_copy['brake'] = 0.0
        df_sorted = df_copy.sort_values('Distance_km')
        df_unique = df_sorted.groupby('Distance_km', as_index=False).agg({
            'speed_kmh': 'mean',
            'target_speed_kmh': 'mean',
            'throttle': 'mean',
            'brake': 'mean',
            'steering': 'mean'
        })

        d_vals = np.asarray(df_unique['Distance_km'], dtype=float)
        interp_speeds.append(np.interp(grid_dist, d_vals, np.asarray(df_unique['speed_kmh'], dtype=float)))
        interp_targets.append(np.interp(grid_dist, d_vals, np.asarray(df_unique['target_speed_kmh'], dtype=float)))
        interp_throttles.append(np.interp(grid_dist, d_vals, np.asarray(df_unique['throttle'], dtype=float)))
        interp_brakes.append(np.interp(grid_dist, d_vals, np.asarray(df_unique['brake'], dtype=float)))
        interp_steerings.append(np.interp(grid_dist, d_vals, np.asarray(df_unique['steering'], dtype=float)))

    # Map each grid distance to its environmental zone using the densest participant dataframe
    ref_df = max(all_dfs, key=len).sort_values('Distance_km').reset_index(drop=True)
    ref_dists = np.asarray(ref_df['Distance_km'], dtype=float)
    nearest_indices = np.searchsorted(ref_dists, grid_dist, side='left')
    nearest_indices = np.clip(nearest_indices, 0, len(ref_df) - 1)
    grid_zones = ref_df['environment_zone'].iloc[nearest_indices].values

    mean_speed = np.mean(interp_speeds, axis=0)
    mean_target = np.mean(interp_targets, axis=0)
    mean_throttle = np.mean(interp_throttles, axis=0)
    mean_brake = np.mean(interp_brakes, axis=0)
    mean_steering = np.mean(interp_steerings, axis=0)

    avg_df = pd.DataFrame({
        'Distance_km': grid_dist,
        'speed_kmh': mean_speed,
        'target_speed_kmh': mean_target,
        'speed_gap_kmh': mean_speed - mean_target,
        'throttle': mean_throttle,
        'brake': mean_brake,
        'steering': mean_steering,
        'environment_zone': grid_zones
    })
    return avg_df


def print_summary_table(summary_df: pd.DataFrame):
    """Prints a structured ASCII summary table to terminal."""
    header = (
        f"{'Zone':<18} | {'Samples':<7} | {'Mean v':<7} | {'Tgt v':<6} | "
        f"{'Speed Gap':<15} | {'RMSE':<6} | {'|Steer|':<7} | {'% Brk':<6} | {'% Under':<8} | {'% Over':<8} | {'Bias Classification':<18}"
    )
    divider = "-" * len(header)
    print("\n" + divider)
    print(header)
    print(divider)

    for _, row in summary_df.iterrows():
        if row['zone'] == 'OVERALL (Blind)':
            print(divider)
        gap_str = f"{row['speed_gap_mean']:+5.1f} +/- {row['speed_gap_std']:3.1f}"
        print(
            f"{row['zone']:<18} | {row['samples']:<7} | {row['actual_speed_mean']:<7.1f} | "
            f"{row['target_speed_mean']:<6.0f} | {gap_str:<15} | {row['rmse_kmh']:<6.1f} | "
            f"{row['mean_abs_steering_deg']:<6.1f}° | {row['pct_braking']:<5.1f}% | {row['pct_underspeed_5kmh']:<7.1f}% | {row['pct_overspeed_5kmh']:<7.1f}% | "
            f"{row['dominant_bias']:<18}"
        )
    print(divider + "\n")


# ==============================================================================
# 2. VISUALIZATION SUITE (4 PLOTS PER DATASET)
# ==============================================================================

def _shade_environmental_zones(ax, dist: np.ndarray, zone_series: pd.Series) -> dict:
    """Helper to shade contiguous environmental zones along the course distance axis."""
    change_indices = np.where(zone_series != zone_series.shift())[0]
    segment_starts = list(change_indices) + [len(zone_series)]

    legend_patches = {}
    for i in range(len(segment_starts) - 1):
        idx_start = segment_starts[i]
        idx_end = segment_starts[i + 1] - 1
        d_start = dist[idx_start]
        d_end = dist[idx_end]
        zone_name = zone_series.iloc[idx_start]
        color = ZONE_COLORS.get(zone_name, '#555555')

        ax.axvspan(d_start, d_end, color=color, alpha=0.18)
        if zone_name not in legend_patches:
            legend_patches[zone_name] = mpatches.Patch(color=color, alpha=0.6, label=zone_name)

    return legend_patches


def plot_speed_gap_boxplot(
    df: pd.DataFrame,
    output_path: str,
    title_suffix: str = ""
):
    """
    Figure 1: Distribution of Speed Gap (v_actual - v_target) by Environmental Zone.
    Y-axis dynamically adapts to fit all recorded data without clipping.
    """
    plt.style.use('dark_background')
    fig, ax = plt.subplots(figsize=(12, 7), dpi=300)

    ordered_zones = [z for z in ZONE_ORDER if z in df['environment_zone'].unique()]
    data_by_zone = [np.asarray(df[df['environment_zone'] == z]['speed_gap_kmh'], dtype=float) for z in ordered_zones]

    # Dynamic Y limits to fit all recorded data comfortably
    raw_min = float(df['speed_gap_kmh'].min())
    raw_max = float(df['speed_gap_kmh'].max())
    y_min = math.floor(min(-10.0, raw_min) / 10.0) * 10.0 - 5.0
    y_max = math.ceil(max(10.0, raw_max) / 10.0) * 10.0 + 5.0

    ax.axhspan(0, y_max, color='#e74c3c', alpha=0.08, label='Over-Speeding Region (v_act > v_tgt)')
    ax.axhspan(y_min, 0, color='#3498db', alpha=0.08, label='Under-Speeding Region (v_act < v_tgt)')
    ax.axhline(0, color='#f1c40f', linestyle='--', linewidth=2, alpha=0.9, label='Target Speed (Gap = 0 km/h)')
    ax.axhline(5, color='#e74c3c', linestyle=':', linewidth=1, alpha=0.5)
    ax.axhline(-5, color='#3498db', linestyle=':', linewidth=1, alpha=0.5)

    bp = ax.boxplot(
        data_by_zone,
        positions=range(len(ordered_zones)),
        patch_artist=True,
        widths=0.5,
        notch=True,
        showmeans=True,
        meanprops=dict(marker='o', markerfacecolor='white', markeredgecolor='black', markersize=6),
        flierprops=dict(marker='.', markerfacecolor='gray', markersize=3, alpha=0.3)
    )

    for patch, zone_name in zip(bp['boxes'], ordered_zones):
        color = ZONE_COLORS.get(zone_name, '#95a5a6')
        patch.set_facecolor(color)
        patch.set_alpha(0.7)
        patch.set_edgecolor('white')

    for median in bp['medians']:
        median.set_color('white')
        median.set_linewidth(2)

    ax.set_xticks(range(len(ordered_zones)))
    ax.set_xticklabels(ordered_zones, fontsize=11, fontweight='bold')
    ax.set_ylabel("Speed Gap: $v_{\\mathrm{actual}} - v_{\\mathrm{target}}$ (km/h)", fontsize=12)
    ax.set_ylim(y_min, y_max)
    ax.set_title(f"Speed Misperception Gap Across Environmental Zones {title_suffix}", fontsize=14, fontweight='bold', pad=15)
    ax.grid(True, linestyle='--', alpha=0.2, axis='y')
    ax.legend(loc='upper right', framealpha=0.8)

    plt.tight_layout()
    fig.savefig(output_path, dpi=300)
    plt.close(fig)
    print(f"[Plot Saved] Speed Gap Box Plot -> {output_path}")


def plot_longitudinal_speed_profile(
    df: pd.DataFrame,
    output_path: str,
    title_suffix: str = ""
):
    """
    Figure 2: Longitudinal Course Speed Profile across 20.0 km.
    Y-axis dynamically scales up to the top speed recorded.
    """
    plt.style.use('dark_background')
    fig, ax = plt.subplots(figsize=(15, 6.5), dpi=300)

    df_sorted = df.sort_values('Distance_km').reset_index(drop=True)
    dist = np.asarray(df_sorted['Distance_km'], dtype=float)
    speed = np.asarray(df_sorted['speed_kmh'], dtype=float)
    target = np.asarray(df_sorted['target_speed_kmh'], dtype=float)

    legend_patches = _shade_environmental_zones(ax, dist, df_sorted['environment_zone'])

    # Actual and Target Speed traces
    ax.plot(dist, speed, color='#00f2fe', linewidth=1.5, label='Actual Speed (km/h)', alpha=0.95)
    ax.plot(dist, target, color='#ff4757', linestyle='--', linewidth=2, label='Target Speed (km/h)', alpha=0.9)

    # Dynamic Y limits to scale up to top speed recorded
    top_speed = max(float(speed.max()), float(target.max()))
    y_top = math.ceil(top_speed / 20.0) * 20.0 + 10.0
    ax.set_ylim(0, y_top)
    ax.set_xlim(0, max(20.0, float(dist.max())))

    ax.set_ylabel("Speed (km/h)", fontsize=12, fontweight='bold')
    ax.set_xlabel("Course Distance (km)", fontsize=12, fontweight='bold')
    ax.set_title(f"20.0 km Longitudinal Speed Profile {title_suffix}", fontsize=14, fontweight='bold', pad=12)
    ax.grid(True, linestyle='--', alpha=0.25)

    handles, labels = ax.get_legend_handles_labels()
    handles += list(legend_patches.values())
    labels += list(legend_patches.keys())
    ax.legend(handles=handles, labels=labels, loc='upper right', ncol=3, framealpha=0.85, fontsize=9)

    plt.tight_layout()
    fig.savefig(output_path, dpi=300)
    plt.close(fig)
    print(f"[Plot Saved] Longitudinal Speed Profile -> {output_path}")


def plot_longitudinal_throttle_profile(
    df: pd.DataFrame,
    output_path: str,
    title_suffix: str = ""
):
    """
    Figure 3: Longitudinal Throttle Input Profile across 20.0 km.
    Shows driver throttle application (0-100%) across environmental zones.
    """
    plt.style.use('dark_background')
    fig, ax = plt.subplots(figsize=(15, 5), dpi=300)

    df_sorted = df.sort_values('Distance_km').reset_index(drop=True)
    dist = np.asarray(df_sorted['Distance_km'], dtype=float)
    thr = np.asarray(df_sorted['throttle'], dtype=float) if 'throttle' in df_sorted.columns else np.zeros_like(dist)

    legend_patches = _shade_environmental_zones(ax, dist, df_sorted['environment_zone'])

    # Throttle trace
    ax.plot(dist, thr * 100.0, color='#2ed573', linewidth=1.2, label='Throttle (%)')

    ax.set_ylabel("Throttle (%)", fontsize=12, fontweight='bold')
    ax.set_xlabel("Course Distance (km)", fontsize=12, fontweight='bold')
    ax.set_ylim(0, 105)
    ax.set_xlim(0, max(20.0, float(dist.max())))
    ax.set_title(f"20.0 km Longitudinal Throttle Profile {title_suffix}", fontsize=14, fontweight='bold', pad=12)
    ax.grid(True, linestyle='--', alpha=0.25)

    handles, labels = ax.get_legend_handles_labels()
    handles += list(legend_patches.values())
    labels += list(legend_patches.keys())
    ax.legend(handles=handles, labels=labels, loc='upper right', ncol=3, framealpha=0.85, fontsize=9)

    plt.tight_layout()
    fig.savefig(output_path, dpi=300)
    plt.close(fig)
    print(f"[Plot Saved] Longitudinal Throttle Profile -> {output_path}")


def plot_longitudinal_brake_profile(
    df: pd.DataFrame,
    output_path: str,
    title_suffix: str = ""
):
    """
    Figure 4: Longitudinal Brake Input Profile across 20.0 km.
    Shows driver brake pedal application (0-100%) across environmental zones.
    """
    plt.style.use('dark_background')
    fig, ax = plt.subplots(figsize=(15, 5), dpi=300)

    df_sorted = df.sort_values('Distance_km').reset_index(drop=True)
    dist = np.asarray(df_sorted['Distance_km'], dtype=float)
    brk = np.asarray(df_sorted['brake'], dtype=float) if 'brake' in df_sorted.columns else np.zeros_like(dist)

    legend_patches = _shade_environmental_zones(ax, dist, df_sorted['environment_zone'])

    # Brake trace with subtle red area highlight so braking events stand out clearly
    brk_pct = brk * 100.0
    ax.plot(dist, brk_pct, color='#ff4757', linewidth=1.3, label='Brake (%)')
    ax.fill_between(dist, 0, brk_pct, color='#ff4757', alpha=0.25)

    ax.set_ylabel("Brake (%)", fontsize=12, fontweight='bold')
    ax.set_xlabel("Course Distance (km)", fontsize=12, fontweight='bold')
    ax.set_ylim(0, 105)
    ax.set_xlim(0, max(20.0, float(dist.max())))
    ax.set_title(f"20.0 km Longitudinal Brake Profile {title_suffix}", fontsize=14, fontweight='bold', pad=12)
    ax.grid(True, linestyle='--', alpha=0.25)

    handles, labels = ax.get_legend_handles_labels()
    handles += list(legend_patches.values())
    labels += list(legend_patches.keys())
    ax.legend(handles=handles, labels=labels, loc='upper right', ncol=3, framealpha=0.85, fontsize=9)

    plt.tight_layout()
    fig.savefig(output_path, dpi=300)
    plt.close(fig)
    print(f"[Plot Saved] Longitudinal Brake Profile -> {output_path}")


def plot_longitudinal_steering_profile(
    df: pd.DataFrame,
    output_path: str,
    title_suffix: str = ""
):
    """
    Figure 4: Longitudinal Steering Angle Profile across 20.0 km.
    Shows driver steering input angle (degrees) across environmental zones to evaluate
    how road curvature and steering demand correlate with perceived speed.
    """
    plt.style.use('dark_background')
    fig, ax = plt.subplots(figsize=(15, 5.5), dpi=300)

    df_sorted = df.sort_values('Distance_km').reset_index(drop=True)
    dist = np.asarray(df_sorted['Distance_km'], dtype=float)
    steering = np.asarray(df_sorted['steering'], dtype=float) if 'steering' in df_sorted.columns else np.zeros_like(dist)

    legend_patches = _shade_environmental_zones(ax, dist, df_sorted['environment_zone'])

    # Zero-degree neutral steering reference line
    ax.axhline(0, color='#ffffff', linestyle='--', linewidth=1.2, alpha=0.6, label='Neutral Steering (0°)')

    # Steering angle trace
    ax.plot(dist, steering, color='#ffa502', linewidth=1.2, label='Steering Angle (°)', alpha=0.95)

    # Dynamic symmetric Y-axis scaled to maximum steering angle recorded
    max_abs_steer = max(15.0, float(np.max(np.abs(steering))))
    y_bound = math.ceil(max_abs_steer / 10.0) * 10.0 + 5.0
    ax.set_ylim(-y_bound, y_bound)
    ax.set_xlim(0, max(20.0, float(dist.max())))

    ax.set_ylabel("Steering Angle (°)", fontsize=12, fontweight='bold')
    ax.set_xlabel("Course Distance (km)", fontsize=12, fontweight='bold')
    ax.set_title(f"20.0 km Longitudinal Steering Angle Profile {title_suffix}", fontsize=14, fontweight='bold', pad=12)
    ax.grid(True, linestyle='--', alpha=0.25)

    handles, labels = ax.get_legend_handles_labels()
    handles += list(legend_patches.values())
    labels += list(legend_patches.keys())
    ax.legend(handles=handles, labels=labels, loc='upper right', ncol=3, framealpha=0.85, fontsize=9)

    plt.tight_layout()
    fig.savefig(output_path, dpi=300)
    plt.close(fig)
    print(f"[Plot Saved] Longitudinal Steering Profile -> {output_path}")


def generate_all_plots(df_longitudinal: pd.DataFrame, df_boxplot: pd.DataFrame, target_folder: str, prefix: str, title_suffix: str):
    """Generates the complete 5-plot visualization suite with clear filename prefixes."""
    os.makedirs(target_folder, exist_ok=True)

    speed_file = os.path.join(target_folder, f"{prefix}_longitudinal_speed_profile.png")
    throttle_file = os.path.join(target_folder, f"{prefix}_longitudinal_throttle_profile.png")
    brake_file = os.path.join(target_folder, f"{prefix}_longitudinal_brake_profile.png")
    steering_file = os.path.join(target_folder, f"{prefix}_longitudinal_steering_profile.png")
    boxplot_file = os.path.join(target_folder, f"{prefix}_speed_gap_by_zone_boxplot.png")

    plot_longitudinal_speed_profile(df_longitudinal, speed_file, title_suffix=title_suffix)
    plot_longitudinal_throttle_profile(df_longitudinal, throttle_file, title_suffix=title_suffix)
    plot_longitudinal_brake_profile(df_longitudinal, brake_file, title_suffix=title_suffix)
    plot_longitudinal_steering_profile(df_longitudinal, steering_file, title_suffix=title_suffix)
    plot_speed_gap_boxplot(df_boxplot, boxplot_file, title_suffix=title_suffix)


# ==============================================================================
# 3. PIPELINE CONTROLLER
# ==============================================================================

def run_analysis_pipeline(
    input_files: list,
    output_dir: str = "analysis_outputs"
):
    """
    Executes the visualization pipeline:
    1. Generates individual participant plots in '<output_dir>/individual/'
    2. Generates spatially-averaged cohort plots in '<output_dir>/averaged/'
    """
    if not input_files:
        print("\n[Notice] No participant data files provided or found.")
        print("To collect participant data, run:")
        print("  python user_study.py --participant-id P01\n")
        print("Once data is collected, analyze it with:")
        print("  python analyze_participant.py\n")
        return

    individual_dir = os.path.join(output_dir, "individual")
    averaged_dir = os.path.join(output_dir, "averaged")
    os.makedirs(individual_dir, exist_ok=True)
    os.makedirs(averaged_dir, exist_ok=True)

    print(f"\n[Pipeline] Ingesting {len(input_files)} participant file(s)...")
    for f in input_files:
        print(f"  - {f}")

    elev_lookup = load_elevation_lookup()
    if elev_lookup is not None:
        print("[Pipeline] Loaded elevation & slope lookup table for correlation analysis.")

    all_dfs = []
    for filepath in sorted(input_files):
        filename = os.path.basename(filepath)
        pid = filename.replace('participant_', '').replace('_data.csv', '')
        df = pd.read_csv(filepath)
        df['participant_id'] = pid
        all_dfs.append(df)

        # Print individual summary table & correlations
        indiv_summary = compute_zone_metrics(df, participant_id=pid)
        print("\n" + "=" * 80)
        print(f"  INDIVIDUAL PARTICIPANT SUMMARY: {pid}")
        print("=" * 80)
        print_summary_table(indiv_summary)
        print_correlation_summary(df, elev_lookup)

        # Render 5 individual plots
        print(f"[Pipeline] Rendering individual plots for Participant '{pid}'...")
        generate_all_plots(
            df_longitudinal=df,
            df_boxplot=df,
            target_folder=individual_dir,
            prefix=f"individual_{pid}",
            title_suffix=f"(Participant: {pid})"
        )

    # Combined / Averaged Cohort Analysis
    combined_df = pd.concat(all_dfs, ignore_index=True)
    combined_summary = compute_zone_metrics(combined_df, participant_id="Averaged_Cohort")

    print("\n" + "=" * 80)
    print(f"  AVERAGED COHORT METRICS SUMMARY (N = {len(all_dfs)} Participants)")
    print("=" * 80)
    print_summary_table(combined_summary)
    print_correlation_summary(combined_df, elev_lookup)

    print(f"[Pipeline] Computing spatially-aligned average across {len(all_dfs)} participant(s)...")
    averaged_longitudinal_df = build_spatially_averaged_dataframe(all_dfs)

    print("[Pipeline] Rendering averaged cohort plots...")
    generate_all_plots(
        df_longitudinal=averaged_longitudinal_df,
        df_boxplot=combined_df,
        target_folder=averaged_dir,
        prefix="averaged",
        title_suffix=f"(Averaged Across N={len(all_dfs)} Participants)"
    )

    print("\n" + "=" * 80)
    print("  ANALYSIS PIPELINE COMPLETED SUCCESSFULLY!")
    print(f"  - Individual Plots: '{os.path.abspath(individual_dir)}'")
    print(f"  - Averaged Plots:   '{os.path.abspath(averaged_dir)}'")
    print("=" * 80 + "\n")


# ==============================================================================
# CLI ENTRY POINT
# ==============================================================================

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    results_dir = os.path.join(script_dir, 'results')

    parser = argparse.ArgumentParser(
        description="Automated Analysis Pipeline: Predictive Modeling of Speed Misperception",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument(
        '-f', '--file',
        type=str,
        default=None,
        help="Path to a single participant CSV file to analyze"
    )
    parser.add_argument(
        '-d', '--dir',
        type=str,
        default=None,
        help="Directory to search for 'participant_*_data.csv' files (default: auto-detected in results/)"
    )
    parser.add_argument(
        '-o', '--output-dir',
        type=str,
        default=None,
        help="Base directory to store 'individual/' and 'averaged/' visualization subfolders (default: user_study/analysis_outputs)"
    )
    parser.add_argument(
        '-c', '--condition',
        type=str,
        default=None,
        help="Optional condition filter (e.g., 'baseline' or 'ar') to analyze only matching participant_*_<condition>_data.csv files"
    )

    args = parser.parse_args()

    # Resolve search directory
    if args.dir:
        search_dir = args.dir
    elif os.path.exists(results_dir):
        search_dir = results_dir
    else:
        search_dir = script_dir

    out_dir = args.output_dir if args.output_dir else os.path.join(script_dir, 'analysis_outputs')

    # Collect files
    if args.file:
        if not os.path.exists(args.file):
            print(f"[Error] File not found: {args.file}")
            sys.exit(1)
        files = [args.file]
    else:
        pattern = f"participant_*_{args.condition.strip().lower()}_data.csv" if args.condition else "participant_*_data.csv"
        files = glob.glob(os.path.join(search_dir, pattern))
        if not files:
            files = glob.glob(os.path.join(script_dir, pattern))
        if not files:
            files = glob.glob(os.path.join(os.getcwd(), pattern))
        files = [f for f in files if not f.endswith('_summary.csv')]

    run_analysis_pipeline(
        input_files=files,
        output_dir=out_dir
    )


if __name__ == '__main__':
    main()
