"""
Route Elevation & Slope Angle Mapper
====================================
Computes road elevation and slope angles (degrees & % grade) along the 20.0 km
Tokyo Shuto Expressway C1 course from 'route_mapping/annotated_route.csv'.

Outputs (saved in route_mapping/):
  1. elevation_slope_profile.png — 2-panel dark-theme longitudinal figure (0.0–20.0 km)
     formatted to match the Speed, Throttle, Brake, and Steering profiles so slopes
     can be directly compared against driver speed misperception.
  2. elevation_profile.csv       — Uniform 5 m spatial lookup table with Elevation (m),
     Relative Elevation (m), Slope Angle (°), Grade (%), Slope Class, and Zone.
"""

import os
import math
import argparse
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.collections import LineCollection
from scipy.signal import savgol_filter, find_peaks

# Master color palette consistent with analyze_participant.py & annotate_route.py
ZONE_COLORS = {
    'Pre-Test': '#6c757d',
    'Urban Expressway': '#00d2d3',
    'Tunnel': '#0984e3',
    'Rural Expressway': '#2ed573',
    'Bridge': '#e056fd',
    'Urban Road': '#f1c40f',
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


def _shade_environmental_zones(ax, dist: np.ndarray, zone_series: pd.Series) -> dict:
    """Shades contiguous environmental zones along the 0–20 km distance axis."""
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

        ax.axvspan(d_start, d_end, color=color, alpha=0.16)
        if zone_name not in legend_patches:
            legend_patches[zone_name] = mpatches.Patch(color=color, alpha=0.6, label=zone_name)

    return legend_patches


def compute_elevation_and_slopes(
    route_df: pd.DataFrame,
    grid_step_m: float = 5.0,
    smooth_window_m: float = 100.0,
    flat_threshold_deg: float = 0.5
) -> pd.DataFrame:
    """
    Resamples route Z onto a uniform horizontal distance grid, applies Savitzky-Golay
    smoothing to filter vehicle suspension bounce, and calculates slope angles (°) and grade (%).
    """
    if 'Z' not in route_df.columns:
        raise ValueError("Input route CSV must contain a 'Z' elevation column.")

    df = route_df.sort_values('Distance_km').drop_duplicates(subset=['Distance_km']).reset_index(drop=True)
    dist_m = np.asarray(df['Distance_km'], dtype=float) * 1000.0
    z_raw = np.asarray(df['Z'], dtype=float)
    x_raw = np.asarray(df['X'], dtype=float)
    y_raw = np.asarray(df['Y'], dtype=float)

    max_m = float(dist_m[-1])
    grid_m = np.arange(0.0, max_m + 1e-6, grid_step_m)
    grid_km = grid_m / 1000.0

    z_interp = np.interp(grid_m, dist_m, z_raw)
    x_interp = np.interp(grid_m, dist_m, x_raw)
    y_interp = np.interp(grid_m, dist_m, y_raw)

    # Map each uniform grid point to its nearest environmental zone
    nearest_idx = np.clip(np.searchsorted(dist_m, grid_m, side='left'), 0, len(df) - 1)
    grid_zones = df['environment_zone'].iloc[nearest_idx].values

    # Smooth elevation profile using Savitzky-Golay filter (odd window >= 5)
    win_pts = max(5, int(round(smooth_window_m / grid_step_m)))
    if win_pts % 2 == 0:
        win_pts += 1
    win_pts = min(win_pts, len(z_interp) if len(z_interp) % 2 == 1 else len(z_interp) - 1)
    z_smooth = savgol_filter(z_interp, window_length=win_pts, polyorder=3)

    # Compute slope angle relative to horizontal run
    dz = np.gradient(z_smooth, grid_step_m)
    # Horizontal step component: sqrt(max(1 - dz^2, eps)) when step is 3D arc length
    ds_horiz = np.sqrt(np.clip(1.0 - dz**2, 1e-6, 1.0))
    slope_rad = np.arctan2(dz, ds_horiz)
    slope_deg = np.degrees(slope_rad)
    grade_pct = np.tan(slope_rad) * 100.0

    z_min = float(np.min(z_smooth))
    rel_elev = z_smooth - z_min

    slope_class = np.where(
        slope_deg > flat_threshold_deg, 'Uphill',
        np.where(slope_deg < -flat_threshold_deg, 'Downhill', 'Flat')
    )

    out_df = pd.DataFrame({
        'Distance_km': np.round(grid_km, 4),
        'X': np.round(x_interp, 3),
        'Y': np.round(y_interp, 3),
        'Elevation_raw_m': np.round(z_interp, 3),
        'Elevation_m': np.round(z_smooth, 3),
        'Relative_Elevation_m': np.round(rel_elev, 3),
        'Slope_deg': np.round(slope_deg, 3),
        'Grade_pct': np.round(grade_pct, 2),
        'Slope_Class': slope_class,
        'environment_zone': grid_zones
    })
    return out_df


def print_elevation_summary(elev_df: pd.DataFrame):
    """Prints a structured per-zone elevation and slope summary table to terminal."""
    header = (
        f"{'Zone':<18} | {'Elev Min':<9} | {'Elev Max':<9} | {'Relief':<7} | "
        f"{'Mean Slope':<10} | {'Max Up':<8} | {'Max Down':<9} | {'% Uphill':<8} | {'% Downhill':<10}"
    )
    divider = "-" * len(header)
    print("\n" + divider)
    print(header)
    print(divider)

    ordered_zones = [z for z in ZONE_ORDER if z in elev_df['environment_zone'].unique()]
    for z in ordered_zones:
        g = elev_df[elev_df['environment_zone'] == z]
        e_min = float(g['Relative_Elevation_m'].min())
        e_max = float(g['Relative_Elevation_m'].max())
        relief = e_max - e_min
        mean_s = float(g['Slope_deg'].mean())
        max_up = float(g['Slope_deg'].max())
        max_dn = float(g['Slope_deg'].min())
        pct_up = float(np.mean(g['Slope_Class'] == 'Uphill') * 100.0)
        pct_dn = float(np.mean(g['Slope_Class'] == 'Downhill') * 100.0)
        print(
            f"{z:<18} | {e_min:>6.1f} m  | {e_max:>6.1f} m  | {relief:>5.1f} m | "
            f"{mean_s:>+8.2f}°  | {max_up:>+6.2f}°  | {max_dn:>+7.2f}°  | {pct_up:>6.1f}%  | {pct_dn:>8.1f}%"
        )

    print(divider)
    print(
        f"Overall Course Relief: {elev_df['Relative_Elevation_m'].max():.1f} m | "
        f"Steepest Uphill: {elev_df['Slope_deg'].max():+.2f}° ({elev_df['Grade_pct'].max():+.1f}%) | "
        f"Steepest Downhill: {elev_df['Slope_deg'].min():+.2f}° ({elev_df['Grade_pct'].min():+.1f}%)\n"
    )


def plot_elevation_and_slope_profile(elev_df: pd.DataFrame, output_path: str, flat_threshold_deg: float = 0.5):
    """
    Generates a 2-panel dark-theme longitudinal Elevation & Slope Angle profile (0–20.0 km)
    aligned visually with the speed, throttle, brake, and steering profiles.
    """
    plt.style.use('dark_background')
    fig, (ax_elev, ax_slope) = plt.subplots(
        2, 1, figsize=(15, 8.8), dpi=300, sharex=True,
        gridspec_kw={'height_ratios': [1.05, 1.0], 'hspace': 0.14}
    )

    dist = np.asarray(elev_df['Distance_km'], dtype=float)
    rel_elev = np.asarray(elev_df['Relative_Elevation_m'], dtype=float)
    slope_deg = np.asarray(elev_df['Slope_deg'], dtype=float)
    zones = elev_df['environment_zone']
    x_max = max(20.0, float(dist.max()))

    # ------------------------------------------------------------------
    # PANEL 1: ELEVATION PROFILE (colored by Uphill / Flat / Downhill)
    # ------------------------------------------------------------------
    legend_patches = _shade_environmental_zones(ax_elev, dist, zones)

    # Color-coded elevation curve segments: coral-red = uphill, cyan-blue = downhill, white = flat
    points = np.array([dist, rel_elev]).T.reshape(-1, 1, 2)
    segments = np.concatenate([points[:-1], points[1:]], axis=1)
    mid_slopes = 0.5 * (slope_deg[:-1] + slope_deg[1:])
    seg_colors = [
        '#ff6b6b' if s > flat_threshold_deg else ('#00d2ff' if s < -flat_threshold_deg else '#e2e8f0')
        for s in mid_slopes
    ]
    lc = LineCollection(segments, colors=seg_colors, linewidths=2.6, zorder=4)
    ax_elev.add_collection(lc)
    ax_elev.fill_between(dist, 0, rel_elev, color='#ffffff', alpha=0.06, zorder=2)

    # Annotate global highest crest and lowest trough
    idx_max_e = int(np.argmax(rel_elev))
    idx_min_e = int(np.argmin(rel_elev))
    ax_elev.scatter([dist[idx_max_e]], [rel_elev[idx_max_e]], color='#ff6b6b', s=55, edgecolor='white', zorder=6)
    ax_elev.annotate(
        f"Peak: +{rel_elev[idx_max_e]:.1f} m\n({dist[idx_max_e]:.2f} km)",
        xy=(dist[idx_max_e], rel_elev[idx_max_e]),
        xytext=(-105, -24),
        textcoords='offset points',
        color='white', fontsize=8.5, fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.25', facecolor='#111827', alpha=0.88, edgecolor='#ff6b6b'),
        arrowprops=dict(arrowstyle='->', color='#ff6b6b', lw=1.2),
        zorder=7
    )

    ax_elev.scatter([dist[idx_min_e]], [rel_elev[idx_min_e]], color='#00d2ff', s=55, edgecolor='white', zorder=6)
    ax_elev.annotate(
        f"Lowest Point: 0.0 m\n({dist[idx_min_e]:.2f} km)",
        xy=(dist[idx_min_e], rel_elev[idx_min_e]),
        xytext=(24, 18),
        textcoords='offset points',
        color='white', fontsize=8.5, fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.25', facecolor='#111827', alpha=0.88, edgecolor='#00d2ff'),
        arrowprops=dict(arrowstyle='->', color='#00d2ff', lw=1.2),
        zorder=7
    )

    y_top_elev = math.ceil(float(rel_elev.max()) / 10.0) * 10.0 + 12.0
    ax_elev.set_ylim(-5, y_top_elev)
    ax_elev.set_xlim(0, x_max)
    ax_elev.set_ylabel("Relative Elevation (m)", fontsize=12, fontweight='bold')
    ax_elev.set_title("20.0 km Course Elevation & Road Slope Profile (Tokyo Shuto Expressway C1)",
                      fontsize=14, fontweight='bold', pad=12)
    ax_elev.grid(True, linestyle='--', alpha=0.25)

    slope_line_handles = [
        plt.Line2D([0], [0], color='#ff6b6b', lw=2.6, label=f'Uphill (> +{flat_threshold_deg:g}°)'),
        plt.Line2D([0], [0], color='#e2e8f0', lw=2.6, label=f'Flat (±{flat_threshold_deg:g}°)'),
        plt.Line2D([0], [0], color='#00d2ff', lw=2.6, label=f'Downhill (< -{flat_threshold_deg:g}°)'),
    ]
    handles = slope_line_handles + list(legend_patches.values())
    labels = [h.get_label() for h in slope_line_handles] + list(legend_patches.keys())
    ax_elev.legend(handles=handles, labels=labels, loc='upper left', ncol=3, framealpha=0.88, fontsize=8.5)

    # ------------------------------------------------------------------
    # PANEL 2: SLOPE ANGLE (°) — Uphill (+) vs. Downhill (-)
    # ------------------------------------------------------------------
    _shade_environmental_zones(ax_slope, dist, zones)

    ax_slope.axhline(0, color='#ffffff', linestyle='--', linewidth=1.2, alpha=0.75, label='Flat Road (0°)')
    ax_slope.axhline(flat_threshold_deg, color='#ff6b6b', linestyle=':', linewidth=0.9, alpha=0.45)
    ax_slope.axhline(-flat_threshold_deg, color='#00d2ff', linestyle=':', linewidth=0.9, alpha=0.45)

    ax_slope.plot(dist, slope_deg, color='#ffffff', linewidth=1.1, alpha=0.9, zorder=4)
    ax_slope.fill_between(dist, 0, slope_deg, where=(slope_deg >= 0), interpolate=True,
                          color='#ff6b6b', alpha=0.50, label='Uphill Slope (+°)', zorder=3)
    ax_slope.fill_between(dist, 0, slope_deg, where=(slope_deg <= 0), interpolate=True,
                          color='#00d2ff', alpha=0.45, label='Downhill Slope (-°)', zorder=3)

    # Annotate prominent uphill and downhill slope peaks (separated by >= 1.5 km)
    min_sep = int(1500 / 5)  # 1.5 km spacing
    up_peaks, _ = find_peaks(slope_deg, height=1.8, distance=min_sep, prominence=0.8)
    dn_peaks, _ = find_peaks(-slope_deg, height=1.8, distance=min_sep, prominence=0.8)

    # Keep top 4 uphill and top 4 downhill peaks by magnitude so labels stay clean
    up_peaks = sorted(up_peaks, key=lambda i: slope_deg[i], reverse=True)[:4]
    dn_peaks = sorted(dn_peaks, key=lambda i: slope_deg[i])[:4]

    for idx in up_peaks:
        ax_slope.scatter([dist[idx]], [slope_deg[idx]], color='#ff6b6b', s=32, edgecolor='white', zorder=6)
        ax_slope.annotate(
            f"+{slope_deg[idx]:.1f}°",
            xy=(dist[idx], slope_deg[idx]),
            xytext=(0, 8),
            textcoords='offset points',
            ha='center', color='#ff9f9f', fontsize=8.5, fontweight='bold',
            zorder=7
        )

    for idx in dn_peaks:
        ax_slope.scatter([dist[idx]], [slope_deg[idx]], color='#00d2ff', s=32, edgecolor='white', zorder=6)
        ax_slope.annotate(
            f"{slope_deg[idx]:.1f}°",
            xy=(dist[idx], slope_deg[idx]),
            xytext=(0, -14),
            textcoords='offset points',
            ha='center', color='#7ee8fa', fontsize=8.5, fontweight='bold',
            zorder=7
        )

    max_abs_slope = max(3.0, float(np.max(np.abs(slope_deg))))
    y_bound = math.ceil(max_abs_slope) + 1.0
    ax_slope.set_ylim(-y_bound, y_bound)
    ax_slope.set_xlim(0, x_max)
    ax_slope.set_ylabel("Road Slope Angle (°)", fontsize=12, fontweight='bold')
    ax_slope.set_xlabel("Course Distance (km)", fontsize=12, fontweight='bold')
    ax_slope.grid(True, linestyle='--', alpha=0.25)
    ax_slope.legend(loc='upper right', ncol=3, framealpha=0.88, fontsize=9)

    fig.subplots_adjust(left=0.065, right=0.985, top=0.94, bottom=0.07)
    fig.savefig(output_path, dpi=300)
    plt.close(fig)
    print(f"[Plot Saved] Elevation & Slope Profile -> {output_path}")


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    parser = argparse.ArgumentParser(
        description="Compute and visualize 20.0 km course elevation and uphill/downhill slope angles."
    )
    parser.add_argument(
        '-i', '--input',
        type=str,
        default=os.path.join(script_dir, 'annotated_route.csv'),
        help="Path to annotated_route.csv"
    )
    parser.add_argument(
        '-o', '--output-plot',
        type=str,
        default=os.path.join(script_dir, 'elevation_slope_profile.png'),
        help="Output path for elevation & slope profile PNG"
    )
    parser.add_argument(
        '--output-csv',
        type=str,
        default=os.path.join(script_dir, 'elevation_profile.csv'),
        help="Output path for uniform 5 m elevation/slope CSV lookup table"
    )
    parser.add_argument(
        '--smooth-m',
        type=float,
        default=100.0,
        help="Savitzky-Golay smoothing window in meters (default: 100.0 m)"
    )
    args = parser.parse_args()

    print(f"[Elevation] Loading route centerline: {args.input}...")
    route_df = pd.read_csv(args.input)

    elev_df = compute_elevation_and_slopes(route_df, smooth_window_m=args.smooth_m)
    elev_df.to_csv(args.output_csv, index=False)
    print(f"[CSV Saved] Elevation & Slope Table ({len(elev_df)} pts) -> {args.output_csv}")

    print_elevation_summary(elev_df)
    plot_elevation_and_slope_profile(elev_df, args.output_plot)


if __name__ == '__main__':
    main()
