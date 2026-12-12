# -*- coding: utf-8 -*-
"""
Análisis de Ingeniería - Bloques 1 y 2
Tarea Semana 3: Diseño de Infraestructura TIC y Conectividad Inalámbrica
para un Ecosistema de Smart Farming (Pastaza, Región Amazónica)
Estándar IEEE 802.15.4 (2.4 GHz vs. Sub-GHz 915 MHz)
"""

import os
import json
import math
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Configurar directorios de salida
BASE_DIR = r"c:\Deberes\Deber 2\Proyecto_SmartFarming_Pastaza"
FIG_DIR = os.path.join(BASE_DIR, "figuras")
os.makedirs(FIG_DIR, exist_ok=True)

# Estilo global profesional para gráficos técnicos
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titlesize": 11.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "axes.labelweight": "bold",
    "legend.fontsize": 9,
    "figure.dpi": 300,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
})

NAVY = "#1B365D"
TEAL = "#008080"
CRIMSON = "#C0392B"
GREEN = "#1E8449"
AMBER = "#D68910"
SLATE = "#4A5568"
LIGHT_BG = "#F8FAFC"


def generar_bloque1():
    """Genera los gráficos de planificación de espectro (Wi-Fi vs 802.15.4) y energía MAC."""
    # =========================================================================
    # FIGURA 1: Solapamiento de espectro Wi-Fi (802.11b) vs IEEE 802.15.4 (2.4 GHz)
    # =========================================================================
    fig, ax = plt.subplots(figsize=(10.5, 4.8))
    fig.patch.set_facecolor("white")
    ax.set_facecolor(LIGHT_BG)

    # Canales Wi-Fi 802.11b no superpuestos: 1 (2412 MHz), 6 (2437 MHz), 11 (2462 MHz), BW = 22 MHz
    wifi_channels = [
        (1, 2412, "#2B6CB0"),
        (6, 2437, "#2B6CB0"),
        (11, 2462, "#2B6CB0"),
    ]
    for ch, fc, color in wifi_channels:
        x = np.linspace(fc - 11, fc + 11, 400)
        # Envolvente espectral realista (coseno elevado / máscara 802.11b de 22 MHz)
        y = 0.92 * np.cos(np.pi * (x - fc) / 22.0) ** 0.6
        ax.fill_between(x, 0, y, color=color, alpha=0.20, zorder=2)
        ax.plot(x, y, color=color, linewidth=2.0, zorder=3)
        ax.text(
            fc, 0.95, f"Wi-Fi Ch {ch}\n({fc} MHz | BW 22 MHz)",
            ha="center", va="bottom", fontsize=9, fontweight="bold", color="#1A365D",
            bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor=color, alpha=0.92)
        )

    # Canales IEEE 802.15.4: ch 11..26, fc = 2405 + 5*(ch - 11), BW = 2 MHz (separación 5 MHz)
    clean_channels = {15, 20, 25, 26}
    for ch in range(11, 27):
        fc = 2405 + 5 * (ch - 11)
        is_clean = ch in clean_channels
        c_fill = GREEN if is_clean else CRIMSON
        c_edge = "#145A32" if is_clean else "#922B21"
        h = 0.62 if is_clean else 0.44
        rect = patches.FancyBboxPatch(
            (fc - 1.0, 0.0), 2.0, h,
            boxstyle="round,pad=0.02,rounding_size=0.18",
            facecolor=c_fill, edgecolor=c_edge, alpha=0.78 if is_clean else 0.55,
            linewidth=1.3, zorder=4
        )
        ax.add_patch(rect)
        ax.text(
            fc, h + 0.03, str(ch),
            ha="center", va="bottom", fontsize=8.5,
            fontweight="bold" if is_clean else "normal",
            color="#0B5345" if is_clean else "#78281F", zorder=5
        )

    # Etiquetas de canales limpios destacados
    for ch, label_y in [(15, 0.77), (20, 0.77), (25, 0.77), (26, 0.77)]:
        fc = 2405 + 5 * (ch - 11)
        ax.annotate(
            "", xy=(fc, 0.65), xytext=(fc, label_y - 0.03),
            arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.2)
        )
    ax.text(2425, 0.79, "Limpio\n2425 MHz", ha="center", va="bottom", fontsize=7.5, color=GREEN, fontweight="bold")
    ax.text(2450, 0.79, "Limpio\n2450 MHz", ha="center", va="bottom", fontsize=7.5, color=GREEN, fontweight="bold")
    ax.text(2477.5, 0.79, "Banda libre de Wi-Fi\nCh 25 (2475) y Ch 26 (2480 MHz)",
            ha="center", va="bottom", fontsize=7.5, color=GREEN, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.2", facecolor="#EAFAF1", edgecolor=GREEN, alpha=0.9))

    # Leyenda personalizada
    legend_handles = [
        patches.Patch(facecolor="#2B6CB0", edgecolor="#2B6CB0", alpha=0.35, label="Wi-Fi IEEE 802.11b (Ch 1, 6, 11 | BW = 22 MHz)"),
        patches.Patch(facecolor=CRIMSON, edgecolor="#922B21", alpha=0.6, label="IEEE 802.15.4 solapados (Ch 11-14, 16-19, 21-24 | BW = 2 MHz)"),
        patches.Patch(facecolor=GREEN, edgecolor="#145A32", alpha=0.8, label="IEEE 802.15.4 ortogonales / limpios (Ch 15, 20, 25, 26)"),
    ]
    ax.legend(handles=legend_handles, loc="upper left", bbox_to_anchor=(0.0, -0.15), ncol=2, frameon=True)

    ax.set_xlim(2398, 2486)
    ax.set_ylim(0, 1.15)
    ax.set_xticks(np.arange(2400, 2486, 5))
    ax.tick_params(axis="x", rotation=45, labelsize=8.5)
    ax.set_yticks([])
    ax.set_xlabel("Frecuencia en la banda ISM de 2.4 GHz (MHz)")
    ax.set_ylabel("Densidad espectral relativa")
    ax.set_title("Mapeo Espectral en 2.4 GHz: Coexistencia Wi-Fi (IEEE 802.11b) vs. IEEE 802.15.4 (Ch 11–26)")
    plt.tight_layout()
    fig1_path = os.path.join(FIG_DIR, "fig1_espectro_wifi_802154.png")
    plt.savefig(fig1_path, dpi=300, bbox_inches="tight")
    plt.close(fig)

    # =========================================================================
    # FIGURA 2: Impacto MAC (Idle Listening & Backoff) en Duty Cycling y Batería
    # =========================================================================
    # Modelo energético basado en transceptor IEEE 802.15.4 típico (TI CC2530 / CC2420 a 3V)
    # I_tx = 29 mA (a 4.5 dBm), I_rx/listen = 20.5 mA, I_sleep = 0.001 mA (1 uA)
    # Batería: 2x AA = 2000 mAh
    I_tx = 29.0       # mA
    I_rx = 20.5       # mA (Idle listening / CCA)
    I_sleep = 0.001   # mA
    cap_mah = 2000.0  # mAh

    # Comparación de Duty Cycle efectivo bajo distintos niveles de saturación Wi-Fi
    escenarios = [
        "Canal limpio\nCh 25/26\n(0% Wi-Fi)",
        "Saturación\nbaja\n(25% Wi-Fi)",
        "Saturación\nmedia\n(55% Wi-Fi)",
        "Planta\nsaturada\n(85% Wi-Fi)"
    ]
    # Tiempo activo por ciclo de 10 s (10,000 ms):
    # Limpio: Tx 8 ms + CCA/ACK 12 ms = 20 ms -> DC = 0.20%
    # Baja: backoff + 1 retransmisión -> Tx 16 ms + Idle/CCA 140 ms -> DC = 1.56%
    # Media: múltiples CCA fallidos + 2 retransmisiones -> Tx 28 ms + Idle/CCA 680 ms -> DC = 7.08%
    # Saturada (Entorno A): escucha inactiva prolongada + 3-4 reintentos -> Tx 45 ms + Idle/CCA 2150 ms -> DC = 21.95%
    t_cycle_ms = 10000.0
    tx_ms = np.array([8.0, 16.0, 28.0, 45.0])
    rx_idle_ms = np.array([12.0, 140.0, 680.0, 2150.0])
    sleep_ms = t_cycle_ms - tx_ms - rx_idle_ms

    dc_pct = 100.0 * (tx_ms + rx_idle_ms) / t_cycle_ms
    i_avg_ma = (tx_ms * I_tx + rx_idle_ms * I_rx + sleep_ms * I_sleep) / t_cycle_ms
    autonomia_dias = (cap_mah / i_avg_ma) / 24.0

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.3))
    fig.patch.set_facecolor("white")

    x_pos = np.arange(len(escenarios))
    bars1 = ax1.bar(x_pos, dc_pct, color=[GREEN, TEAL, AMBER, CRIMSON], width=0.55, edgecolor=NAVY)
    ax1.set_title("(a) Degradación del Duty Cycling por Idle Listening")
    ax1.set_ylabel("Ciclo de trabajo activo efectivo (%)")
    ax1.set_xticks(x_pos)
    ax1.set_xticklabels(escenarios, fontsize=8.5)
    ax1.set_ylim(0, 26)
    for bar, dc, i_m in zip(bars1, dc_pct, i_avg_ma):
        ax1.text(
            bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.6,
            f"{dc:.2f}%\n({i_m:.2f} mA)",
            ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=NAVY
        )

    bars2 = ax2.bar(x_pos, autonomia_dias, color=[GREEN, TEAL, AMBER, CRIMSON], width=0.55, edgecolor=NAVY)
    ax2.set_title("(b) Autonomía estimada de batería (2000 mAh)")
    ax2.set_ylabel("Días de operación continua (escala log)")
    ax2.set_yscale("log")
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(escenarios, fontsize=8.5)
    ax2.set_ylim(10, 4000)
    for bar, d in zip(bars2, autonomia_dias):
        ax2.text(
            bar.get_x() + bar.get_width() / 2, d * 1.18,
            f"{d:.0f} días",
            ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=NAVY
        )

    plt.suptitle("Impacto de la Interferencia Co-Canal Wi-Fi en la Capa MAC (CSMA/CA) y el Bloque de Energía",
                 fontsize=11.5, fontweight="bold", color=NAVY, y=1.02)
    plt.tight_layout()
    fig2_path = os.path.join(FIG_DIR, "fig2_mac_idle_listening_energia.png")
    plt.savefig(fig2_path, dpi=300, bbox_inches="tight")
    plt.close(fig)

    return {
        "clean_channels_802154": [15, 20, 25, 26],
        "clean_freqs_mhz": [2425, 2450, 2475, 2480],
        "duty_cycle_clean_pct": round(float(dc_pct[0]), 2),
        "duty_cycle_saturated_pct": round(float(dc_pct[-1]), 2),
        "i_avg_clean_ma": round(float(i_avg_ma[0]), 4),
        "i_avg_saturated_ma": round(float(i_avg_ma[-1]), 4),
        "battery_days_clean": round(float(autonomia_dias[0]), 1),
        "battery_days_saturated": round(float(autonomia_dias[-1]), 1),
    }


def fspl_db(d_m, f_hz):
    c = 299792458.0
    return 20.0 * np.log10(d_m) + 20.0 * np.log10(f_hz) + 20.0 * np.log10(4.0 * np.pi / c)


def weissberger_db(f_ghz, d_f_m):
    """Modelo MED de Weissberger (1982) para atenuación por vegetación/follaje."""
    d_f = np.asarray(d_f_m, dtype=float)
    loss = np.where(
        d_f <= 14.0,
        0.45 * (f_ghz ** 0.284) * d_f,
        1.33 * (f_ghz ** 0.284) * (d_f ** 0.588)
    )
    return loss


def generar_bloque2():
    """Calcula FSPL, Zona de Fresnel, atenuación por follaje húmedo y genera figuras 3 y 4."""
    c = 299792458.0
    d_target = 1200.0  # 1.2 km
    f_24 = 2.4e9       # 2.4 GHz
    f_915 = 915e6      # 915 MHz

    lam_24 = c / f_24
    lam_915 = c / f_915

    fspl_24 = float(fspl_db(d_target, f_24))
    fspl_915 = float(fspl_db(d_target, f_915))
    delta_fspl = fspl_24 - fspl_915

    # Primera Zona de Fresnel en el punto medio (d1 = d2 = 600 m)
    d1 = d2 = d_target / 2.0
    r1_24 = math.sqrt(lam_24 * d1 * d2 / d_target)
    r1_915 = math.sqrt(lam_915 * d1 * d2 / d_target)
    r1_24_60 = 0.6 * r1_24
    r1_915_60 = 0.6 * r1_915

    # Atenuación por follaje (d_f = 100 m de vegetación densa en plantación amazónica)
    df_ref = 100.0
    lw_24 = float(weissberger_db(2.4, df_ref))
    lw_915 = float(weissberger_db(0.915, df_ref))
    # Factor adicional por humedad relativa >85% (película de agua superficial en hojas tropicales)
    # Referencia: ITU-R P.833 / literatura de propagación en vegetación húmeda (absorción dieléctrica mayor a 2.4 GHz)
    hum_24 = 3.5   # dB adicionales por agua en follaje a 2.4 GHz
    hum_915 = 1.2  # dB adicionales a 915 MHz
    l_fol_total_24 = lw_24 + hum_24
    l_fol_total_915 = lw_915 + hum_915

    # Presupuesto de enlace (Link Budget) comparativo a 1.2 km con 100 m de follaje húmedo
    ptx_24 = 4.5      # dBm (ej. TI CC2530 / AT86RF233 máx típico)
    ptx_915 = 10.0    # dBm (típico Sub-GHz IEEE 802.15.4 / CC1310 hasta 14 dBm; también calculamos a 4.5 dBm)
    ptx_915_eq = 4.5  # dBm (comparación a igual potencia Tx)
    gtx = 2.15        # dBi (dipolo estándar)
    grx = 2.15        # dBi
    srx_24 = -100.0   # dBm sensibilidad típica IEEE 802.15.4 2.4 GHz
    srx_915 = -110.0  # dBm sensibilidad típica Sub-GHz 915 MHz (BPSK/FSK menor tasa)

    prx_24 = ptx_24 + gtx + grx - fspl_24 - l_fol_total_24
    prx_915_eq = ptx_915_eq + gtx + grx - fspl_915 - l_fol_total_915
    prx_915_std = ptx_915 + gtx + grx - fspl_915 - l_fol_total_915

    margin_24 = prx_24 - srx_24
    margin_915_eq = prx_915_eq - srx_915
    margin_915_std = prx_915_std - srx_915

    # =========================================================================
    # FIGURA 3: FSPL vs Distancia y Atenuación por Follaje Húmedo
    # =========================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.4))
    fig.patch.set_facecolor("white")

    d_vec = np.linspace(50, 1500, 300)
    ax1.plot(d_vec, fspl_db(d_vec, f_24), color=CRIMSON, lw=2.3, label="2.4 GHz (IEEE 802.15.4)")
    ax1.plot(d_vec, fspl_db(d_vec, f_915), color=GREEN, lw=2.3, label="915 MHz (Sub-GHz)")
    ax1.axvline(1200, color=NAVY, linestyle=":", lw=1.4)
    ax1.scatter([1200, 1200], [fspl_24, fspl_915], color=[CRIMSON, GREEN], zorder=5, s=55)
    ax1.annotate(f"2.4 GHz @ 1.2 km\n{fspl_24:.2f} dB", xy=(1200, fspl_24), xytext=(720, fspl_24 + 4),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON), fontsize=8.5, fontweight="bold", color=CRIMSON)
    ax1.annotate(f"915 MHz @ 1.2 km\n{fspl_915:.2f} dB\n(Ventaja: -{delta_fspl:.2f} dB)",
                 xy=(1200, fspl_915), xytext=(620, fspl_915 - 15),
                 arrowprops=dict(arrowstyle="->", color=GREEN), fontsize=8.5, fontweight="bold", color=GREEN)
    ax1.set_title("(a) Pérdidas en el Espacio Libre (Friis - FSPL)")
    ax1.set_xlabel("Distancia de enlace d (m)")
    ax1.set_ylabel("Pérdida FSPL (dB)")
    ax1.legend(loc="lower right")
    ax1.set_ylim(60, 112)

    df_vec = np.linspace(5, 300, 300)
    l24_vec = weissberger_db(2.4, df_vec) + hum_24 * (1 - np.exp(-df_vec / 40.0))
    l915_vec = weissberger_db(0.915, df_vec) + hum_915 * (1 - np.exp(-df_vec / 40.0))
    ax2.plot(df_vec, l24_vec, color=CRIMSON, lw=2.3, label="2.4 GHz (follaje + humedad >85%)")
    ax2.plot(df_vec, l915_vec, color=GREEN, lw=2.3, label="915 MHz (follaje + humedad >85%)")
    ax2.axvline(100, color=NAVY, linestyle=":", lw=1.4)
    ax2.scatter([100, 100], [l_fol_total_24, l_fol_total_915], color=[CRIMSON, GREEN], zorder=5, s=55)
    ax2.annotate(f"2.4 GHz @ 100 m\n{l_fol_total_24:.2f} dB", xy=(100, l_fol_total_24), xytext=(135, l_fol_total_24 + 7),
                 arrowprops=dict(arrowstyle="->", color=CRIMSON), fontsize=8.5, fontweight="bold", color=CRIMSON)
    ax2.annotate(f"915 MHz @ 100 m\n{l_fol_total_915:.2f} dB", xy=(100, l_fol_total_915), xytext=(145, l_fol_total_915 - 8),
                 arrowprops=dict(arrowstyle="->", color=GREEN), fontsize=8.5, fontweight="bold", color=GREEN)
    ax2.set_title("(b) Atenuación por Follaje Húmedo (Weissberger + HR >85%)")
    ax2.set_xlabel("Profundidad de vegetación densa d_f (m)")
    ax2.set_ylabel("Atenuación adicional por follaje (dB)")
    ax2.legend(loc="upper left")

    plt.suptitle("Ingeniería de Propagación en Campo Abierto Amazónico (Pastaza, d = 1.2 km)",
                 fontsize=11.5, fontweight="bold", color=NAVY, y=1.02)
    plt.tight_layout()
    fig3_path = os.path.join(FIG_DIR, "fig3_fspl_y_follaje.png")
    plt.savefig(fig3_path, dpi=300, bbox_inches="tight")
    plt.close(fig)

    # =========================================================================
    # FIGURA 4: Perfil de la Primera Zona de Fresnel y Presupuesto de Enlace
    # =========================================================================
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.8, 4.4), gridspec_kw={"width_ratios": [1.35, 1.0]})
    fig.patch.set_facecolor("white")

    x_m = np.linspace(0, d_target, 400)
    h_los = 12.0  # Altura de mástil sugerida para despeje agrícola (12 m Gateway y torre)
    # Perfil elipsoidal r1(x)
    r_24_x = np.sqrt(lam_24 * x_m * (d_target - x_m) / d_target)
    r_915_x = np.sqrt(lam_915 * x_m * (d_target - x_m) / d_target)

    # Dosel vegetal amazónico (altura promedio 4.5 m)
    canopy = 4.5 + 0.6 * np.sin(x_m / 35.0) + 0.4 * np.cos(x_m / 17.0)
    ax1.fill_between(x_m, 0, canopy, color="#2E7D32", alpha=0.35, label="Dosel de cultivo húmedo (~4.5 m)")
    ax1.plot(x_m, canopy, color="#1B5E20", lw=1.2)

    # Línea de vista (LoS)
    ax1.plot([0, d_target], [h_los, h_los], "k--", lw=1.2, label="Línea de Vista (LoS, h = 12 m)")

    # Elipsoides de Fresnel
    ax1.fill_between(x_m, h_los - r_915_x, h_los + r_915_x, color=GREEN, alpha=0.14)
    ax1.plot(x_m, h_los + r_915_x, color=GREEN, lw=1.8, label=f"1.ª Zona Fresnel 915 MHz (r₁={r1_915:.2f} m)")
    ax1.plot(x_m, h_los - r_915_x, color=GREEN, lw=1.8)
    ax1.plot(x_m, h_los - 0.6 * r_915_x, color=GREEN, lw=1.1, ls=":", label=f"60% Despeje 915 MHz ({r1_915_60:.2f} m)")

    ax1.fill_between(x_m, h_los - r_24_x, h_los + r_24_x, color=CRIMSON, alpha=0.16)
    ax1.plot(x_m, h_los + r_24_x, color=CRIMSON, lw=1.8, label=f"1.ª Zona Fresnel 2.4 GHz (r₁={r1_24:.2f} m)")
    ax1.plot(x_m, h_los - r_24_x, color=CRIMSON, lw=1.8)

    # Torres Tx y Rx
    ax1.plot([0, 0], [0, h_los], color=NAVY, lw=3.0)
    ax1.plot([d_target, d_target], [0, h_los], color=NAVY, lw=3.0)
    ax1.scatter([0, d_target], [h_los, h_los], color=NAVY, s=45, zorder=6)
    ax1.text(25, h_los + 1.2, "Mote\nCampo", fontsize=8, fontweight="bold", color=NAVY)
    ax1.text(d_target - 155, h_los + 1.2, "Gateway\nTIC", fontsize=8, fontweight="bold", color=NAVY)

    ax1.set_title("(a) Perfil de la 1.ª Zona de Fresnel (d = 1.2 km)")
    ax1.set_xlabel("Distancia horizontal (m)")
    ax1.set_ylabel("Altura sobre el terreno (m)")
    ax1.set_ylim(0, 24)
    ax1.legend(loc="upper right", fontsize=7.5)

    # (b) Margen de enlace (Link Budget Margin)
    labels_lb = ["2.4 GHz\n(4.5 dBm)", "915 MHz\n(4.5 dBm)", "915 MHz\n(10 dBm)"]
    margins = [margin_24, margin_915_eq, margin_915_std]
    colors_lb = [CRIMSON if m < 0 else GREEN for m in margins]
    bars = ax2.bar(labels_lb, margins, color=colors_lb, width=0.52, edgecolor=NAVY)
    ax2.axhline(0, color="black", lw=1.2)
    ax2.set_title("(b) Margen de Enlace a 1.2 km\n(FSPL + 100 m follaje húmedo)")
    ax2.set_ylabel("Margen sobre sensibilidad Rx (dB)")
    ax2.set_ylim(-31, 18)
    for b, m in zip(bars, margins):
        y_txt = m + 1.0 if m >= 0 else m - 1.5
        estado = "VIABLE" if m > 0 else "INVIABLE"
        ax2.text(b.get_x() + b.get_width() / 2, y_txt, f"{m:+.1f} dB\n({estado})",
                 ha="center", va="bottom" if m >= 0 else "top", fontsize=8.5, fontweight="bold",
                 color=GREEN if m > 0 else CRIMSON)

    plt.tight_layout()
    fig4_path = os.path.join(FIG_DIR, "fig4_zona_fresnel.png")
    plt.savefig(fig4_path, dpi=300, bbox_inches="tight")
    plt.close(fig)

    return {
        "distance_m": d_target,
        "lambda_24_m": round(lam_24, 4),
        "lambda_915_m": round(lam_915, 4),
        "fspl_24_db": round(fspl_24, 2),
        "fspl_915_db": round(fspl_915, 2),
        "delta_fspl_db": round(delta_fspl, 2),
        "fresnel_r1_24_m": round(r1_24, 2),
        "fresnel_r1_915_m": round(r1_915, 2),
        "fresnel_60_24_m": round(r1_24_60, 2),
        "fresnel_60_915_m": round(r1_915_60, 2),
        "weissberger_100m_24_db": round(lw_24, 2),
        "weissberger_100m_915_db": round(lw_915, 2),
        "foliage_wet_total_24_db": round(l_fol_total_24, 2),
        "foliage_wet_total_915_db": round(l_fol_total_915, 2),
        "prx_24_dbm": round(prx_24, 2),
        "prx_915_eq_dbm": round(prx_915_eq, 2),
        "prx_915_std_dbm": round(prx_915_std, 2),
        "margin_24_db": round(margin_24, 2),
        "margin_915_eq_db": round(margin_915_eq, 2),
        "margin_915_std_db": round(margin_915_std, 2),
    }


def generar_diagrama_pipeline():
    """Genera el diagrama de arquitectura del flujo de datos (Data Pipeline) para la página 9."""
    fig, ax = plt.subplots(figsize=(11.0, 4.6))
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    ax.axis("off")

    def draw_box(x, y, w, h, title, body, fc, ec, title_color="white"):
        # Cabecera
        header = patches.FancyBboxPatch(
            (x, y + h - 0.65), w, 0.65,
            boxstyle="round,pad=0.02,rounding_size=0.12",
            facecolor=ec, edgecolor=ec, lw=1.2, zorder=3
        )
        # Cuerpo
        box = patches.FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.02,rounding_size=0.12",
            facecolor=fc, edgecolor=ec, lw=1.5, zorder=2
        )
        ax.add_patch(box)
        ax.add_patch(header)
        ax.text(x + w / 2, y + h - 0.32, title, ha="center", va="center",
                fontsize=8.5, fontweight="bold", color=title_color, zorder=4)
        ax.text(x + w / 2, y + (h - 0.65) / 2, body, ha="center", va="center",
                fontsize=7.8, color="#1A202C", zorder=4, linespacing=1.35)

    # Columna 1: Entornos de Sensado
    draw_box(0.2, 2.55, 2.5, 1.75, "ENTORNO A: POSTCOSECHA",
             "Motes 802.15.4 (2.4 GHz)\nCanal limpio: Ch 25 / Ch 26\nTemp., Humedad grano\nDuty Cycle < 1% | CC2530",
             "#EBF8FF", NAVY)
    draw_box(0.2, 0.35, 2.5, 1.85, "ENTORNO B: CAMPO ABIERTO",
             "8+ Motes 802.15.4 Sub-GHz\n915 MHz | Multi-hop (1.2 km)\nHumedad suelo, Temp., Sol\nCC1310 / SX1276 (Follaje)",
             "#EAFAF1", GREEN)

    # Columna 2: Gateway / Edge
    draw_box(3.45, 1.25, 2.35, 2.25, "GATEWAY TIC (EDGE)",
             "Coordinador Dual-Band\n(2.4 GHz + 915 MHz)\nAgregación y filtrado\nBuffer local SQLite\nValidación CRC / ACK",
             "#FEF9E7", AMBER)

    # Columna 3: Transporte / Broker
    draw_box(6.55, 1.45, 2.0, 1.85, "TRANSPORTE & BROKER",
             "Backhaul Ethernet / 4G\nProtocolo MQTT sobre TLS\nTópicos por lote agrícola\nQoS 1 (garantía entrega)",
             "#F4ECF7", "#6C3483")

    # Columna 4: Plataforma / ERP
    draw_box(9.2, 2.55, 2.35, 1.75, "ANALÍTICA & DASHBOARD",
             "InfluxDB / PostgreSQL\nAlertas de riego automático\nKPIs microclimáticos\nPanel web / móvil",
             "#E8F8F5", TEAL)
    draw_box(9.2, 0.35, 2.35, 1.85, "INTEGRACIÓN ERP",
             "API REST (JSON/HTTPS)\nTrazabilidad postcosecha\nControl de secado/empaque\nHistóricos de producción",
             "#FDEDEC", CRIMSON)

    # Flechas de flujo
    arrow_kw = dict(arrowstyle="-|>,head_width=0.25,head_length=0.4", lw=1.8)
    ax.annotate("", xy=(3.42, 2.75), xytext=(2.72, 3.35), arrowprops=dict(color=NAVY, **arrow_kw))
    ax.annotate("", xy=(3.42, 1.95), xytext=(2.72, 1.30), arrowprops=dict(color=GREEN, **arrow_kw))
    ax.annotate("", xy=(6.52, 2.38), xytext=(5.82, 2.38), arrowprops=dict(color=AMBER, **arrow_kw))
    ax.annotate("", xy=(9.17, 3.35), xytext=(8.57, 2.65), arrowprops=dict(color=TEAL, **arrow_kw))
    ax.annotate("", xy=(9.17, 1.30), xytext=(8.57, 2.05), arrowprops=dict(color=CRIMSON, **arrow_kw))

    # Etiquetas sobre flechas
    ax.text(3.07, 3.35, "Ch 25/26", fontsize=7.5, color=NAVY, fontweight="bold", ha="center",
            bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.85))
    ax.text(3.07, 1.15, "915 MHz\nMulti-hop", fontsize=7.2, color=GREEN, fontweight="bold", ha="center",
            bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.85))
    ax.text(6.18, 2.65, "MQTT\nTLS", fontsize=7.5, color=AMBER, fontweight="bold", ha="center")

    ax.set_xlim(0, 11.75)
    ax.set_ylim(0.0, 4.65)
    ax.set_title("Arquitectura del Flujo de Datos (Data Pipeline) — Ecosistema Smart Farming Pastaza",
                 fontsize=12, fontweight="bold", color=NAVY, pad=8)
    plt.tight_layout()
    fig6_path = os.path.join(FIG_DIR, "fig6_data_pipeline.png")
    plt.savefig(fig6_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    res1 = generar_bloque1()
    res2 = generar_bloque2()
    generar_diagrama_pipeline()

    summary = {"bloque1": res1, "bloque2": res2}
    out_json = os.path.join(BASE_DIR, "resultados_analiticos.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    print("=== RESULTADOS ANALITICOS VERIFICADOS ===")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
