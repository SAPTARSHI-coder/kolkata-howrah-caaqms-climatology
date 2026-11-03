#!/usr/bin/env python3
"""
Generate Publication-Grade Figure 1 and Figure 5 (Urban Climate).
"""
import os
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from scipy.interpolate import make_interp_spline

# Typography
plt.rcParams['font.sans-serif'] = ['Helvetica', 'Arial', 'DejaVu Sans']
plt.rcParams['font.family'] = 'sans-serif'

DATA_DIR = os.path.join(os.path.dirname(__file__), '../data/Cleaned_Station_Data')
from pathlib import Path
OUT_FIG_DIR = str(Path(__file__).resolve().parent.parent / 'figures')
os.makedirs(OUT_FIG_DIR, exist_ok=True)

def plot_fig1_study_area_map(output_path=os.path.join(OUT_FIG_DIR, "fig1_study_area_map.png")):
    """
    Generates Figure 1: High-resolution cartographic map of the 13 CAAQMS stations
    across the Kolkata-Howrah conurbation with accurate Hooghly River geometry,
    archetype classification, scale bar, north arrow, and regional locator inset.
    """
    stations = [
        # (Name, Code, Lat, Lon, Archetype, (dx_pt, dy_pt), ha)
        ("Dasnagar", "DN", 22.5920, 88.3050, "Heavy Industrial", (-8, 5), "right"),
        ("Ghusuri", "GH", 22.5820, 88.3160, "Heavy Industrial", (-8, -10), "right"),
        ("Barrackpore", "SVSPA", 22.7660, 88.3650, "Industrial/Suburban", (10, -3), "left"),
        ("Padmapukur", "PP", 22.5651, 88.3072, "Industrial/Suburban", (-10, -2), "right"),
        ("Bidhannagar", "BN", 22.5800, 88.4330, "Traffic Corridors", (-8, 8), "right"),
        ("Rabindra Bharati", "RBU", 22.5930, 88.3720, "Traffic Corridors", (10, 2), "left"),
        ("Ballygunge", "BG", 22.5260, 88.3690, "Commercial/Residential", (10, -2), "left"),
        ("Belur Math", "BM", 22.6360, 88.3520, "Commercial/Residential", (-10, 2), "right"),
        ("Jadavpur", "JD", 22.4990, 88.3710, "Commercial/Residential", (10, -3), "left"),
        ("Botanical Garden", "BOG", 22.5470, 88.2940, "Green Background", (10, 4), "left"),
        ("Fort William", "FW", 22.5530, 88.3440, "Green Background", (10, 3), "left"),
        ("Victoria Memorial", "VC", 22.5440, 88.3430, "Green Background", (10, -7), "left"),
        ("Rabindra Sarovar", "RS", 22.5080, 88.3580, "Green Background", (-10, 3), "right"),
    ]

    archetype_colors = {
        "Heavy Industrial": "#d62728",       # Crimson red
        "Industrial/Suburban": "#ff7f0e",    # Orange
        "Traffic Corridors": "#dfb828",      # Gold
        "Commercial/Residential": "#1f77b4", # Steel blue
        "Green Background": "#2ca02c",       # Forest green
    }

    # True Hooghly River centerline waypoints (North to South, including Garden Reach bend)
    river_waypoints = np.array([
        [88.346, 22.785],
        [88.348, 22.766],  # West of Barrackpore (SVSPA at 88.365 is on East Bank)
        [88.355, 22.740],
        [88.362, 22.710],
        [88.364, 22.685],
        [88.362, 22.660],
        [88.359, 22.645],
        [88.358, 22.636],  # East of Belur Math (BM at 88.352 is on West Bank)
        [88.363, 22.615],
        [88.360, 22.600],
        [88.351, 22.585],  # Between Ghusuri (88.316) and RBU (88.372)
        [88.343, 22.570],
        [88.334, 22.555],  # West of Fort William (88.344) & Victoria Memorial (88.343)
        [88.323, 22.544],
        [88.306, 22.538],  # Garden Reach bend south of Botanical Garden (22.547, 88.294)
        [88.290, 22.536],
        [88.278, 22.515],
        [88.268, 22.485],
    ])

    t = np.linspace(0, 1, len(river_waypoints))
    t_smooth = np.linspace(0, 1, 400)
    spl_lon = make_interp_spline(t, river_waypoints[:, 0], k=3)(t_smooth)
    spl_lat = make_interp_spline(t, river_waypoints[:, 1], k=3)(t_smooth)

    fig, ax = plt.subplots(figsize=(9.5, 11), dpi=300)
    ax.set_facecolor("#f9fbfd")

    # Subtle background grid
    ax.grid(True, linestyle="--", linewidth=0.5, color="#cbd5e1", alpha=0.7, zorder=1)

    # Plot Hooghly River channel (outer water ribbon + inner thalweg line)
    ax.plot(spl_lon, spl_lat, color="#93c5fd", linewidth=11, solid_capstyle="round",
            alpha=0.65, zorder=2)
    ax.plot(spl_lon, spl_lat, color="#2563eb", linewidth=2.2, solid_capstyle="round",
            alpha=0.9, zorder=3, label="_nolegend_")

    # River label offset cleanly from channel centerline
    ax.text(88.338, 22.606, "Hooghly River (Ganges)", fontsize=10, fontweight="bold",
            fontstyle="italic", color="#1e40af", rotation=66, ha="center", va="center",
            path_effects=[pe.withStroke(linewidth=3, foreground="white")], zorder=4)

    # Bank labels
    ax.text(88.292, 22.608, "HOWRAH\n(West Bank)", fontsize=13, fontweight="bold",
            color="#64748b", alpha=0.55, ha="center", va="center", zorder=2)
    ax.text(88.405, 22.545, "KOLKATA\n(East Bank)", fontsize=13, fontweight="bold",
            color="#64748b", alpha=0.55, ha="center", va="center", zorder=2)

    # Plot stations grouped by archetype for clean legend
    plotted_archetypes = set()
    for name, code, lat, lon, arch, (dx, dy), ha in stations:
        label = arch if arch not in plotted_archetypes else "_nolegend_"
        plotted_archetypes.add(arch)
        ax.scatter(lon, lat, s=135, facecolor=archetype_colors[arch],
                   edgecolor="#111827", linewidth=1.4, zorder=5, label=label)
        ax.annotate(
            f"{name} ({code})",
            xy=(lon, lat),
            xytext=(dx, dy),
            textcoords="offset points",
            ha=ha,
            va="center",
            fontsize=8.8,
            fontweight="bold",
            color="#0f172a",
            path_effects=[pe.withStroke(linewidth=2.5, foreground="white")],
            zorder=6,
        )

    # Bounds
    ax.set_xlim(88.260, 88.460)
    ax.set_ylim(22.480, 22.790)
    ax.set_xlabel("Longitude (°E)", fontsize=11, fontweight="bold")
    ax.set_ylabel("Latitude (°N)", fontsize=11, fontweight="bold")
    # ax.set_title removed for clean journal standard (caption provides title)

    # Legend
    leg = ax.legend(title="Station Archetype", loc="upper left", frameon=True,
                    facecolor="white", edgecolor="#cbd5e1", fontsize=9.2, title_fontsize=9.8)
    leg.get_title().set_fontweight("bold")

    # 5 km Scale Bar
    sb_lon0, sb_lat0 = 88.385, 22.490
    sb_len = 5.0 / (111.32 * np.cos(np.radians(22.55)))
    ax.plot([sb_lon0, sb_lon0 + sb_len], [sb_lat0, sb_lat0], color="#0f172a", lw=3, zorder=6)
    ax.plot([sb_lon0, sb_lon0], [sb_lat0 - 0.002, sb_lat0 + 0.002], color="#0f172a", lw=2, zorder=6)
    ax.plot([sb_lon0 + sb_len, sb_lon0 + sb_len], [sb_lat0 - 0.002, sb_lat0 + 0.002], color="#0f172a", lw=2, zorder=6)
    ax.text(sb_lon0 + sb_len / 2, sb_lat0 + 0.004, "5 km", ha="center", va="bottom",
            fontsize=9.5, fontweight="bold", color="#0f172a")

    # North Arrow
    na_lon, na_lat = 88.442, 22.685
    ax.annotate("", xy=(na_lon, na_lat + 0.025), xytext=(na_lon, na_lat),
                arrowprops=dict(facecolor="#0f172a", width=3, headwidth=9), zorder=6)
    ax.text(na_lon, na_lat - 0.006, "N", ha="center", va="top",
            fontsize=11, fontweight="bold", color="#0f172a")

    # Regional Locator Inset (Upper Right)
    ax_ins = ax.inset_axes([0.68, 0.76, 0.29, 0.21])
    ax_ins.set_facecolor("#e0f2fe")
    wb_lon = [86.0, 87.5, 88.5, 89.8, 89.2, 88.9, 88.6, 88.1, 87.5, 86.8, 86.0]
    wb_lat = [23.5, 24.5, 26.5, 26.3, 25.0, 22.5, 21.6, 21.6, 21.7, 22.4, 23.5]
    ax_ins.fill(wb_lon, wb_lat, facecolor="#f1f5f9", edgecolor="#475569", linewidth=0.9)
    ax_ins.plot([88.26, 88.46, 88.46, 88.26, 88.26],
                [22.48, 22.48, 22.79, 22.79, 22.48],
                color="#dc2626", linewidth=1.8)
    ax_ins.scatter([88.35], [22.57], color="#dc2626", s=25, zorder=5)
    ax_ins.text(87.8, 23.4, "West Bengal\n(India)", fontsize=7.5, fontweight="bold",
                color="#334155", ha="center")
    ax_ins.text(88.35, 21.85, "Bay of Bengal", fontsize=6.8, fontstyle="italic",
                color="#0369a1", ha="center")
    ax_ins.set_xlim(85.8, 90.0)
    ax_ins.set_ylim(21.4, 26.8)
    ax_ins.set_xticks([])
    ax_ins.set_yticks([])
    ax_ins.set_title("Regional Setting", fontsize=8, fontweight="bold", pad=3)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved publication-grade Figure 1 to {output_path}")

def compute_kernel_polar_surface(ws, wd_deg, pm25, u_max=4.5, n_u=45, n_theta=72,
                                 h_u=0.45, h_theta_deg=18.0, min_weight=1.5):
    """
    Computes the Nadaraya-Watson Gaussian kernel-smoothed bivariate polar surface
    C(u, theta) exactly matching Equation (7) in Section 2.4.
    """
    valid = np.isfinite(ws) & np.isfinite(wd_deg) & np.isfinite(pm25) & (ws >= 0.05) & (ws <= u_max * 1.2)
    u_obs = np.asarray(ws[valid], dtype=float)
    th_obs = np.radians(np.asarray(wd_deg[valid], dtype=float))
    c_obs = np.asarray(pm25[valid], dtype=float)

    # Bin raw observations to speed up kernel convolution
    u_bins = np.linspace(0.0, u_max * 1.05, 30)
    th_bins = np.linspace(0.0, 2.0 * np.pi, 36 + 1)
    u_idx = np.clip(np.digitize(u_obs, u_bins) - 1, 0, len(u_bins) - 2)
    th_idx = np.clip(np.digitize(th_obs, th_bins) - 1, 0, len(th_bins) - 2)

    bin_counts = np.zeros((len(th_bins) - 1, len(u_bins) - 1))
    bin_sums = np.zeros((len(th_bins) - 1, len(u_bins) - 1))
    np.add.at(bin_counts, (th_idx, u_idx), 1.0)
    np.add.at(bin_sums, (th_idx, u_idx), c_obs)

    non_empty = bin_counts > 0
    u_centers = 0.5 * (u_bins[:-1] + u_bins[1:])
    th_centers = 0.5 * (th_bins[:-1] + th_bins[1:])
    TH_B, U_B = np.meshgrid(th_centers, u_centers, indexing="ij")

    u_b = U_B[non_empty]
    th_b = TH_B[non_empty]
    w_b = bin_counts[non_empty]
    c_b = bin_sums[non_empty] / w_b

    # Target evaluation grid for smooth pcolormesh
    u_grid = np.linspace(0.0, u_max, n_u)
    th_grid = np.linspace(0.0, 2.0 * np.pi, n_theta)
    TH_G, U_G = np.meshgrid(th_grid, u_grid, indexing="ij")

    h_theta = np.radians(h_theta_deg)
    C_surf = np.full_like(TH_G, np.nan, dtype=float)

    for i in range(n_theta):
        for j in range(n_u):
            du = (U_G[i, j] - u_b) / h_u
            # Circular angular distance in [-pi, pi]
            dth = np.arctan2(np.sin(TH_G[i, j] - th_b), np.cos(TH_G[i, j] - th_b)) / h_theta
            kern = np.exp(-0.5 * (du**2 + dth**2)) * w_b
            total_k = np.sum(kern)
            if total_k >= min_weight:
                C_surf[i, j] = np.sum(kern * c_b) / total_k

    return TH_G, U_G, C_surf

def plot_fig5_bivariate_polar_plots(output_path=os.path.join(OUT_FIG_DIR, "fig5_bivariate_polar_plots.png")):
    """
    Generates Figure 5: Smooth Gaussian-kernel Bivariate Polar Concentration Surfaces
    for Ghusuri (Howrah West Bank), Victoria Memorial (Kolkata East Bank), and Fort William
    (Kolkata East Bank) across Winter (Nov-Feb) and Summer Monsoon (Jun-Sep).
    """
    sites = [
        ("GH", "Ghusuri (Howrah – West Bank Industrial Core)"),
        ("VC", "Victoria Memorial (Kolkata – East Bank Central Parkland)"),
        ("FW", "Fort William (Kolkata – East Bank Parkland Background)"),
    ]

    station_dfs = {}
    for code, _ in sites:
        f24 = os.path.join(DATA_DIR, f"{code}_2024_MLL.xlsx")
        f25 = os.path.join(DATA_DIR, f"{code}_2025_MLL.xlsx")
        dfs = []
        if os.path.exists(f24):
            dfs.append(pd.read_excel(f24))
        if os.path.exists(f25):
            dfs.append(pd.read_excel(f25))
        df_comb = pd.concat(dfs, ignore_index=True)
        df_comb['DateTime'] = pd.to_datetime(df_comb['DateTime'])
        df_comb = df_comb.set_index('DateTime')
        station_dfs[code] = df_comb

    fig, axes = plt.subplots(2, 3, figsize=(15, 9.8), subplot_kw=dict(projection="polar"), dpi=300)
    fig.suptitle("Bivariate Polar Concentration Surfaces: Winter Advection vs. Monsoonal Ventilation",
                 fontsize=14, fontweight="bold", y=0.98)

    seasons = [
        ("Winter (Nov–Feb)", [11, 12, 1, 2], 20, 145, "YlOrRd"),
        ("Monsoon (Jun–Sep)", [6, 7, 8, 9], 5, 45, "YlOrRd"),
    ]

    for row_idx, (season_label, months, vmin, vmax, cmap_name) in enumerate(seasons):
        mappable = None
        for col_idx, (code, title) in enumerate(sites):
            ax = axes[row_idx, col_idx]
            ax.set_theta_zero_location("N")
            ax.set_theta_direction(-1)  # Clockwise compass convention (0=N, 90=E, 180=S, 270=W)
            ax.set_facecolor("#fefce8")

            df = station_dfs[code]
            sub = df[df.index.month.isin(months)]

            TH_G, U_G, C_surf = compute_kernel_polar_surface(
                sub["WS"].values, sub["WD"].values, sub["PM2.5"].values,
                u_max=4.5, n_u=50, n_theta=90, h_u=0.45, h_theta_deg=18.0
            )

            mappable = ax.pcolormesh(TH_G, U_G, C_surf, cmap=cmap_name,
                                     vmin=vmin, vmax=vmax, shading="gouraud")

            levels = np.linspace(vmin, vmax, 6)
            ax.contour(TH_G, U_G, np.nan_to_num(C_surf, nan=vmin),
                       levels=levels, colors="black", linewidths=0.4, alpha=0.35)

            ax.set_ylim(0, 4.5)
            ax.set_yticks([1.0, 2.5, 4.0])
            ax.set_yticklabels(["1 m/s", "2.5", "4 m/s"], fontsize=7.5, color="#334155")
            ax.set_rlabel_position(32)
            ax.set_xticks(np.radians([0, 45, 90, 135, 180, 225, 270, 315]))
            ax.set_xticklabels(["N", "NE", "E", "SE", "S", "SW", "W", "NW"],
                               fontsize=8.5, fontweight="bold")
            ax.grid(True, linestyle="--", linewidth=0.5, color="#475569", alpha=0.5)

            if row_idx == 0:
                ax.set_title(title, fontsize=10, fontweight="bold", pad=14)

        # Shared colorbar per seasonal row
        cbar_ax = fig.add_axes([0.92, 0.54 - row_idx * 0.44, 0.014, 0.36])
        cb = fig.colorbar(mappable, cax=cbar_ax)
        cb.set_label(f"PM$_{{2.5}}$ ($\mu$g m$^{{-3}}$)\n{season_label}", fontsize=9.5, fontweight="bold")

    plt.subplots_adjust(left=0.04, right=0.89, top=0.90, bottom=0.05, wspace=0.24, hspace=0.22)
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved smooth kernel-estimated Figure 5 to {output_path}")

if __name__ == '__main__':
    plot_fig1_study_area_map()
    plot_fig5_bivariate_polar_plots()
