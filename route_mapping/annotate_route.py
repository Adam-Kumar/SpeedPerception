import os
import argparse
import pandas as pd
import matplotlib
import numpy as np
from scipy.spatial import KDTree


ZONE_COLORS = {
    'Pre-Test': '#6c757d',
    'Urban Expressway': '#00d2d3',
    'Tunnel': '#0984e3',
    'Rural Expressway': '#2ed573',
    'Bridge': '#e056fd',
    'Urban Road': '#f1c40f',
    'Unlabeled': '#ffffff'
}


def save_static_route_map(df: pd.DataFrame, output_path: str):
    """Generates and saves a high-resolution static 2D map with labeled environmental sections and km markers."""
    import matplotlib.pyplot as plt

    plt.style.use('dark_background')
    fig, ax = plt.subplots(figsize=(14, 9), dpi=300)

    # Plot contiguous segments cleanly as bold lines + scatter
    zones = df['environment_zone'].values
    xs = df['X'].values
    ys = df['Y'].values
    dists = df['Distance_km'].values

    seen = set()
    segments = []
    start_idx = 0
    for i in range(1, len(df) + 1):
        if i == len(df) or zones[i] != zones[start_idx]:
            z = zones[start_idx]
            seg_end = min(i + 1, len(df))
            color = ZONE_COLORS.get(z, '#ffffff')
            lbl = z if z not in seen else None
            seen.add(z)
            ax.plot(
                xs[start_idx:seg_end],
                ys[start_idx:seg_end],
                color=color,
                linewidth=4.5,
                solid_capstyle='round',
                label=lbl,
                zorder=3
            )
            segments.append((start_idx, i - 1, z, color))
            start_idx = i

    # Mark Start & Finish points clearly
    ax.scatter([xs[0]], [ys[0]], color='#2ed573', s=130, edgecolor='white', linewidth=1.8, zorder=6)
    ax.annotate(
        "START (0.0 km)",
        xy=(xs[0], ys[0]),
        xytext=(-130, 14),
        textcoords='offset points',
        color='#2ed573',
        fontsize=10,
        fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.3', facecolor='black', alpha=0.88, edgecolor='#2ed573'),
        arrowprops=dict(arrowstyle='->', color='#2ed573', lw=1.4),
        zorder=7
    )

    ax.scatter([xs[-1]], [ys[-1]], color='#ff4757', s=140, marker='s', edgecolor='white', linewidth=1.8, zorder=6)
    ax.annotate(
        f"FINISH ({dists[-1]:.1f} km)",
        xy=(xs[-1], ys[-1]),
        xytext=(24, -22),
        textcoords='offset points',
        color='#ff4757',
        fontsize=10,
        fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.3', facecolor='black', alpha=0.88, edgecolor='#ff4757'),
        arrowprops=dict(arrowstyle='->', color='#ff4757', lw=1.4),
        zorder=7
    )

    # Add clean 2.5 km milestone ticks along the route (positioned cleanly off the road)
    km_offsets = {
        2.5: (-42, -4),
        5.0: (-36, -18),
        7.5: (10, 10),
        10.0: (-42, -16),
        12.5: (-44, -16),
        15.0: (-42, -14),
        17.5: (-46, -4),
    }
    for km_mark, (kx, ky) in km_offsets.items():
        idx_km = int(np.argmin(np.abs(dists - km_mark)))
        ax.scatter([xs[idx_km]], [ys[idx_km]], color='white', s=40, edgecolor='black', linewidth=1.0, zorder=5)
        ax.annotate(
            f"{km_mark:g} km",
            xy=(xs[idx_km], ys[idx_km]),
            xytext=(kx, ky),
            textcoords='offset points',
            color='#e2e8f0',
            fontsize=8.0,
            fontweight='bold',
            zorder=6
        )

    # Non-overlapping alternating callout offsets for each of the 11 route segments
    label_offsets = [
        (38, 16),     # 0: Pre-Test (0.0-0.8) -> right
        (44, -6),     # 1: Urban Exp 1 (0.8-1.6) -> right
        (44, -10),    # 2: Tunnel 1 (1.6-3.7) -> right
        (-155, -8),   # 3: Urban Exp 2 (3.7-4.2) -> left
        (58, 22),     # 4: Tunnel 2 (4.2-6.2) -> upper-right
        (-150, -34),  # 5: Urban Exp 3 (6.2-8.7) -> lower-left
        (42, 34),     # 6: Rural Exp (8.7-12.3) -> upper-right
        (-135, -36),  # 7: Bridge 1 (12.3-13.8) -> lower-left
        (42, 34),     # 8: Urban Exp 4 (13.8-15.6) -> upper-right
        (-145, -18),  # 9: Bridge 2 (15.6-17.4) -> left
        (-95, -46),   # 10: Urban Road (17.4-20.0) -> below
    ]
    for seg_idx, (s_i, e_i, z_name, z_col) in enumerate(segments):
        mid_i = (s_i + e_i) // 2
        d0, d1 = dists[s_i], dists[e_i]
        # Skip tiny sub-0.3 km transition labels to keep map uncluttered (still shown in color & legend)
        if (d1 - d0) < 0.35 and seg_idx not in (0, len(segments) - 1):
            continue
        dx_off, dy_off = label_offsets[seg_idx % len(label_offsets)]
        ax.annotate(
            f"{z_name}\n({d0:.1f}–{d1:.1f} km)",
            xy=(xs[mid_i], ys[mid_i]),
            xytext=(dx_off, dy_off),
            textcoords='offset points',
            color='white',
            fontsize=8.5,
            fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.25', facecolor='#111827', alpha=0.88, edgecolor=z_col, lw=1.2),
            arrowprops=dict(arrowstyle='-', color=z_col, lw=1.0, alpha=0.85),
            zorder=6
        )

    ax.set_title("Tokyo Shuto Expressway C1 — Annotated 20.0 km Course Map", fontsize=15, fontweight='bold', pad=14)
    ax.set_xlabel("X Coordinate (m)", fontsize=11, fontweight='bold')
    ax.set_ylabel("Y Coordinate (m)", fontsize=11, fontweight='bold')
    ax.set_aspect('equal', adjustable='datalim')
    ax.margins(x=0.14, y=0.14)
    ax.invert_xaxis()
    ax.grid(True, linestyle='--', alpha=0.2)
    ax.legend(loc='upper right', framealpha=0.88, fontsize=10, title="Environmental Zones", title_fontsize=10)

    plt.tight_layout()
    fig.savefig(output_path, dpi=300)
    plt.close(fig)
    print(f"[Plot Saved] Static Route Map -> {output_path}")


def main():
    parser = argparse.ArgumentParser(description="Annotate Tokyo C1 mapping lap and export static + interactive maps.")
    parser.add_argument('--no-show', action='store_true', help="Save annotated CSV and static PNG without opening interactive window")
    args = parser.parse_args()

    if args.no_show:
        matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    # Script directory resolution
    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_in = os.path.join(script_dir, 'mapping_lap.csv') if not os.path.exists('mapping_lap.csv') else 'mapping_lap.csv'
    csv_out = os.path.join(script_dir, 'annotated_route.csv')
    static_map_out = os.path.join(script_dir, 'route_map_static.png')

    # 1. Load recorded mapping lap
    print(f"Loading {csv_in}...")
    df = pd.read_csv(csv_in)

    # --- CALCULATE DISTANCE COVERED ---
    df['dx'] = df['X'].diff()
    df['dy'] = df['Y'].diff()

    if 'Z' in df.columns:
        df['dz'] = df['Z'].diff()
        step_distances = np.sqrt(df['dx']**2 + df['dy']**2 + df['dz']**2)
    else:
        step_distances = np.sqrt(df['dx']**2 + df['dy']**2)

    step_distances = pd.Series(step_distances).fillna(0)
    df['Distance_km'] = step_distances.cumsum() / 1000.0
    df = df.drop(columns=['dx', 'dy', 'dz'], errors='ignore')

    # Initialize binary indicator columns and environment zone string
    zones = [
        'is_pre_test', 'is_urban_expressway', 'in_tunnel',
        'is_rural_expressway', 'is_bridge', 'is_urban_road'
    ]
    for zone in zones:
        df[zone] = 0
    df['environment_zone'] = 'Unlabeled'

    def apply_zone(df_target, start_t, end_t, col_name, label_name):
        if end_t is None:
            mask = (df_target['Timestamp'] >= start_t)
        else:
            mask = (df_target['Timestamp'] >= start_t) & (df_target['Timestamp'] <= end_t)
        df_target.loc[mask, col_name] = 1
        df_target.loc[mask, 'environment_zone'] = label_name

    # --- APPLY SPECIFIED TIMESTAMPS ---
    apply_zone(df, 0, 25, 'is_pre_test', 'Pre-Test')
    apply_zone(df, 25, 40, 'is_urban_expressway', 'Urban Expressway')
    apply_zone(df, 40, 82, 'in_tunnel', 'Tunnel')
    apply_zone(df, 82, 93, 'is_urban_expressway', 'Urban Expressway')
    apply_zone(df, 93, 145, 'in_tunnel', 'Tunnel')
    apply_zone(df, 145, 190, 'is_urban_expressway', 'Urban Expressway')
    apply_zone(df, 190, 255, 'is_rural_expressway', 'Rural Expressway')
    apply_zone(df, 255, 282, 'is_bridge', 'Bridge')
    apply_zone(df, 282, 320, 'is_urban_expressway', 'Urban Expressway')
    apply_zone(df, 320, 356, 'is_bridge', 'Bridge')
    apply_zone(df, 356, None, 'is_urban_road', 'Urban Road')

    # Trim the dataframe to cap the track at exactly 20.0 km
    df = df[df['Distance_km'] <= 20.0].reset_index(drop=True)
    df.to_csv(csv_out, index=False)
    print(f"Success! Saved '{csv_out}' with {len(df)} logged points.")

    # Save static labeled map in route_mapping/
    save_static_route_map(df, static_map_out)

    if args.no_show:
        return

    # ==========================================
    # INTERACTIVE VISUALIZATION WITH PROXIMITY SNAPPING
    # ==========================================
    xy_coords = df[['X', 'Y']].to_numpy()
    kdtree = KDTree(xy_coords)

    plt.style.use('dark_background')
    fig, ax = plt.subplots(figsize=(14, 9))

    for zone_name, color in ZONE_COLORS.items():
        subset = df[df['environment_zone'] == zone_name]
        if not subset.empty:
            ax.scatter(subset['X'], subset['Y'], color=color, s=20, label=zone_name)

    ax.set_title("Tokyo Expressway C1 - Interactive Map")
    ax.set_xlabel("X Coordinate")
    ax.set_ylabel("Y Coordinate")
    ax.grid(True, alpha=0.2)
    ax.legend(loc='upper right')

    # --- INITIALIZE AT START LINE (t = 0s) ---
    first_row = df.iloc[0]
    car_marker, = ax.plot([first_row['X']], [first_row['Y']], 'ro', markersize=12, markeredgecolor='white', zorder=10)

    initial_text = (f"Timestamp: {first_row['Timestamp']:.1f}s\n"
                    f"Distance: {first_row['Distance_km']:.2f} km\n"
                    f"Coords: X: {first_row['X']:.1f}, Y: {first_row['Y']:.1f}\n"
                    f"Zone: {first_row['environment_zone']}")

    info_box = ax.text(0.37, 0.98, initial_text, transform=ax.transAxes,
                       color='white', fontsize=12, verticalalignment='top',
                       bbox=dict(boxstyle='round', facecolor='black', alpha=0.8, edgecolor='gray'))

    is_dragging = False

    def snap_to_route(mouse_x, mouse_y):
        _, idx = kdtree.query([mouse_x, mouse_y])
        row = df.iloc[idx]

        car_marker.set_data([row['X']], [row['Y']])
        info_box.set_text(f"Timestamp: {row['Timestamp']:.1f}s\n"
                          f"Distance: {row['Distance_km']:.2f} km\n"
                          f"Coords: X: {row['X']:.1f}, Y: {row['Y']:.1f}\n"
                          f"Zone: {row['environment_zone']}")
        fig.canvas.draw_idle()

    def on_press(event):
        nonlocal is_dragging
        if event.inaxes == ax:
            is_dragging = True
            snap_to_route(event.xdata, event.ydata)

    def on_motion(event):
        if is_dragging and event.inaxes == ax:
            snap_to_route(event.xdata, event.ydata)

    def on_release(event):
        nonlocal is_dragging
        is_dragging = False

    fig.canvas.mpl_connect('button_press_event', on_press)
    fig.canvas.mpl_connect('motion_notify_event', on_motion)
    fig.canvas.mpl_connect('button_release_event', on_release)

    plt.gca().invert_xaxis()
    plt.show()


if __name__ == '__main__':
    main()
