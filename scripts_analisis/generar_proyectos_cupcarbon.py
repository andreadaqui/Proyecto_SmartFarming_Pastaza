# -*- coding: utf-8 -*-
"""
Generador de Proyectos Nativos de CupCarbon (Klaines 8.3)
Escenario A: IEEE 802.15.4 @ 2.4 GHz (con interferencia Wi-Fi 802.11b en Postcosecha)
Escenario B: IEEE 802.15.4 Sub-GHz @ 915 MHz (con modelo de pérdidas por follaje húmedo)
Ubicación: Provincia de Pastaza (Sector agrícola Puyo / UEA, Ecuador)
"""

import os
import math
import json
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

BASE_DIR = r"c:\Deberes\Deber 2\Proyecto_SmartFarming_Pastaza"
FIG_DIR = os.path.join(BASE_DIR, "figuras")
os.makedirs(FIG_DIR, exist_ok=True)


def haversine_m(lat1, lon1, lat2, lon2):
    R = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


# =============================================================================
# COORDENADAS GEOGRÁFICAS REALES - PROVINCIA DE PASTAZA (PUYO / VÍA TENA)
# Gateway TIC en zona administrativa/postcosecha; 8 motes en lotes hasta 1.20 km
# =============================================================================
NODES_BASE = [
    # (id, tipo_dev, nombre_rol, lon, lat, script, capa)
    # tipo_dev: 4 = BASE_STATION (Gateway), 1 = SENSOR (StdSensorNode)
    (1, 4, "Gateway_TIC",       -78.00200, -1.46650, "gateway.csc",         0),
    # Capa 1: Relays cercanos (~390 m del Gateway)
    (2, 1, "Mote_Lote1_Norte",  -77.99865, -1.46530, "mote_relay_1.csc",    1),
    (3, 1, "Mote_Lote1_Centro", -77.99850, -1.46650, "mote_relay_1.csc",    1),
    (4, 1, "Mote_Lote1_Sur",    -77.99865, -1.46770, "mote_relay_1.csc",    1),
    # Capa 2: Relays intermedios (~785 m del Gateway)
    (5, 1, "Mote_Lote2_Norte",  -77.99505, -1.46500, "mote_relay_2.csc",    2),
    (6, 1, "Mote_Lote2_Centro", -77.99495, -1.46650, "mote_relay_2.csc",    2),
    (7, 1, "Mote_Lote2_Sur",    -77.99505, -1.46800, "mote_relay_2.csc",    2),
    # Capa 3: Periferia de cultivo (~1.20 km del Gateway)
    (8, 1, "Mote_Perif_Norte",  -77.99130, -1.46540, "mote_periferico.csc", 3),
    (9, 1, "Mote_Perif_Sur",    -77.99122, -1.46740, "mote_periferico.csc", 3),
]

# Nodos interferentes Wi-Fi empresarial (IEEE 802.11b, 2.4 GHz) en Planta Postcosecha (solo Escenario A)
WIFI_INTERFERERS = [
    (10, 1, "WiFi_ERP_AP1",     -78.00110, -1.46575, "wifi_interferer.csc", -1),
    (11, 1, "WiFi_ERP_AP2",     -77.99960, -1.46715, "wifi_interferer.csc", -1),
]

# =============================================================================
# SCRIPTS SENSCRIPT (.csc) DEBIDAMENTE DOCUMENTADOS CON COMENTARIOS DE INGENIERÍA
# =============================================================================
SCRIPT_GATEWAY = """// =========================================================================
// SCRIPT: gateway.csc (Nodo Coordinador / Pasarela TIC - ID 1)
// Arquitectura: WSN Smart Farming Pastaza - Enrutamiento Multi-Salto
// Función: Escucha permanente, recepción de telemetría (humedad del suelo),
//          conteo de paquetes recibidos (PDR) y registro en archivo de salida.
// =========================================================================
set rx_count 0
atget id myid
print Gateway_TIC_Activo
loop
// Recepción bloqueante con ventana de espera de 2000 ms
receive pkt 2000
if (pkt != "")
  // Desempaquetado de trama estructurada: ORIGEN#SALTO#HUMEDAD#TEMP
  rdata pkt origen salto hum temp
  inc rx_count
  mark 1
  printfile GW_RX origen salto hum temp rx_count
  cprint GW_RX origen hum rx_count
  delay 150
  mark 0
end
"""

SCRIPT_PERIFERICO = """// =========================================================================
// SCRIPT: mote_periferico.csc (Nodos Periféricos Capa 3 - IDs 8 y 9)
// Distancia al Gateway: ~1.20 km | Enrutamiento: Multi-salto (hacia Capa 2)
// Rutina: Duty Cycling (Activo -> Sensado -> Tx -> Sleep profundo)
// =========================================================================
atget id myid
// Definir siguiente salto (Next-Hop) hacia Capa 2 según ID de nodo
if (myid == 8)
  set nexthop 5
else
  set nexthop 7
end
set tx_count 0
loop
// 1. FASE ACTIVA: Despertar del microcontrolador y adquisición de sensor
mark 1
// Lectura analógica nativa del sensor (en SenScript: areadsensor)
areadsensor raw
if (raw != "X")
  rdata raw tag sid hum
else
  // Simulación microclimática Pastaza: Humedad del suelo entre 68% y 94%
  randb hum 68 94
end
// Simulación de temperatura ambiente amazónica (22 C a 31 C)
randb temp 22 31
// 2. ENCAPSULAMIENTO Y TRANSMISIÓN MULTI-SALTO
// Formato trama: ID_ORIGEN#CONTADOR_SALTOS#HUMEDAD#TEMPERATURA
data trama myid 1 hum temp
send trama nexthop
inc tx_count
battery bat
printfile TX_L3 myid nexthop hum bat tx_count
delay 200
// 3. FASE DE SUSPENSIÓN (SLEEP / DUTY CYCLING < 2.5%)
// Apaga indicador activo y entra en reposo de 9800 ms (ciclo total = 10 s)
mark 0
delay 9800
"""

SCRIPT_RELAY_2 = """// =========================================================================
// SCRIPT: mote_relay_2.csc (Nodos Relays Intermedios Capa 2 - IDs 5, 6 y 7)
// Distancia al Gateway: ~785 m | Función: Sensado local + Reenvío Capa 3->1
// =========================================================================
atget id myid
if (myid == 5)
  set nexthop 2
end
if (myid == 6)
  set nexthop 3
end
if (myid == 7)
  set nexthop 4
end
set ciclo 0
set tx_count 0
loop
// Ventana de escucha para reenvío de paquetes provenientes de Capa 3 (1500 ms)
receive pkt 1500
if (pkt != "")
  rdata pkt origen saltos hum temp
  inc saltos
  data fwd origen saltos hum temp
  mark 1
  send fwd nexthop
  delay 150
  mark 0
end
inc ciclo
// Cada 6 ventanas (~10 s), adquiere su propia medición microclimática
if (ciclo >= 6)
  set ciclo 0
  mark 1
  areadsensor raw
  if (raw != "X")
    rdata raw tag sid hum
  else
    randb hum 70 95
  end
  randb temp 22 30
  data trama myid 1 hum temp
  send trama nexthop
  inc tx_count
  battery bat
  printfile TX_L2 myid nexthop hum bat tx_count
  delay 150
  mark 0
end
// Periodo de reposo corto para ahorro energético (Duty Cycling)
delay 150
"""

SCRIPT_RELAY_1 = """// =========================================================================
// SCRIPT: mote_relay_1.csc (Nodos Relays Cercanos Capa 1 - IDs 2, 3 y 4)
// Distancia al Gateway: ~390 m | Función: Sensado local + Reenvío al Gateway
// =========================================================================
atget id myid
set nexthop 1
set ciclo 0
set tx_count 0
loop
// Ventana de escucha para reenviar tráfico multi-salto hacia el Gateway (ID 1)
receive pkt 1200
if (pkt != "")
  rdata pkt origen saltos hum temp
  inc saltos
  data fwd origen saltos hum temp
  mark 1
  send fwd nexthop
  delay 120
  mark 0
end
inc ciclo
// Cada 8 ventanas (~10 s), transmite telemetría local de humedad y temperatura
if (ciclo >= 8)
  set ciclo 0
  mark 1
  areadsensor raw
  if (raw != "X")
    rdata raw tag sid hum
  else
    randb hum 65 92
  end
  randb temp 23 31
  data trama myid 1 hum temp
  send trama nexthop
  inc tx_count
  battery bat
  printfile TX_L1 myid nexthop hum bat tx_count
  delay 120
  mark 0
end
// Retorno a reposo para optimización del bloque de energía
delay 100
"""

SCRIPT_WIFI_INTERFERER = """// =========================================================================
// SCRIPT: wifi_interferer.csc (Generador de Interferencia Wi-Fi 802.11b)
// Ubicación: Planta Industrial de Postcosecha (Entorno A - 2.4 GHz)
// Función: Emite ráfagas continuas de tráfico ERP saturando la banda 2.4 GHz
// =========================================================================
atget id myid
loop
mark 1
data ruido WIFI_ERP_BURST myid 2412
send ruido *
delay 150
mark 0
delay 100
"""


def crear_proyecto_cupcarbon(folder_name, scenario_cfg):
    proj_dir = os.path.join(BASE_DIR, folder_name)
    subdirs = [
        "config",
        os.path.join("config", "nodes"),
        os.path.join("config", "sensor_radios"),
        "scripts", "logs", "results", "gps", "natevents", "network", "tmp", "agents", "xbee"
    ]
    for sd in subdirs:
        os.makedirs(os.path.join(proj_dir, sd), exist_ok=True)

    # 1. Archivo principal .cup
    cup_content = "\n".join([
        "CupCarbon v. Klaines 8.3",
        "----------------",
        f"name:{folder_name}",
        "zoom:15",
        "centerposition_la:-1.4665",
        "centerposition_lo:-77.9968",
        "map:0",
        "display_details:true",
        "draw_radio_links:true",
        "draw_sensor_arrows:true",
        "radio_links_color:0",
        "draw_marker_arrows:false",
        "display_rl_distance:true",
        "propagation:false",
        "display_marker_distance:false",
        "display_radio_messages:true",
        "draw_script_file_name:true",
        "display_print_messages:true",
        "display_all_routes:false",
    ]) + "\n"
    with open(os.path.join(proj_dir, f"{folder_name}.cup"), "w", encoding="utf-8", newline="\n") as f:
        f.write(cup_content)

    # 2. Parámetros de simulación (config/simulationParams.cfg)
    sim_params = "\n".join([
        "simulationtime:3600.0",
        "mobility:false",
        "simulationspeed:50",
        "arrowspeed:50",
        "log:true",
        "results:true",
        "acktype:0.0",
        f"ackproba:{scenario_cfg['ackproba']}",
        "acklinks:true",
        "ack:true",
        "symmetricalinks:true",
        "clockdrift:false",
        "visibility:false",
        "results_writing_period:10.0",
        "mac_layer:true",
        f"macproba:{scenario_cfg['macproba']}",
    ]) + "\n"
    with open(os.path.join(proj_dir, "config", "simulationParams.cfg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(sim_params)

    # 3. Guardar scripts .csc
    scripts_map = {
        "gateway.csc": SCRIPT_GATEWAY,
        "mote_periferico.csc": SCRIPT_PERIFERICO,
        "mote_relay_2.csc": SCRIPT_RELAY_2,
        "mote_relay_1.csc": SCRIPT_RELAY_1,
    }
    if scenario_cfg["include_wifi"]:
        scripts_map["wifi_interferer.csc"] = SCRIPT_WIFI_INTERFERER

    for sname, scontent in scripts_map.items():
        with open(os.path.join(proj_dir, "scripts", sname), "w", encoding="utf-8", newline="\n") as f:
            f.write(scontent.strip() + "\n")

    # 4. Crear nodos y módulos de radio
    nodes = list(NODES_BASE)
    if scenario_cfg["include_wifi"]:
        nodes.extend(WIFI_INTERFERERS)

    for nid, dtype, role, lon, lat, script_name, capa in nodes:
        prefix = "basestation" if dtype == 4 else "sensor"
        node_fname = f"{prefix}_{nid}"

        node_lines = [
            "List of parameters",
            "------------------------------------------",
            f"device_type:{dtype}",
            f"device_id:{nid}",
            f"device_longitude:{lon}",
            f"device_latitude:{lat}",
            "device_elevation:0.0",
            "device_radius:10.0",
            "device_hide:0",
        ]
        if dtype == 1:
            node_lines.append("device_pic:0")
        node_lines.extend([
            "device_draw_battery:1",
            "device_sensor_unit_radius:25.0",
            f"device_script_file_name:{script_name}",
        ])
        with open(os.path.join(proj_dir, "config", "nodes", node_fname), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(node_lines) + "\n")

        # Módulo de radio correspondiente
        is_wifi = (capa == -1)
        if is_wifi:
            std = "WIFI"
            ch = 1
            radius = 480.0
            etx = 0.000180
            erx = 0.000120
            esleep = 0.000001
            elisten = 0.000120
            drate = 11000000
        else:
            std = scenario_cfg["radio_standard"]
            ch = scenario_cfg["channel"]
            radius = scenario_cfg["radio_radius"]
            etx = scenario_cfg["etx"]
            erx = scenario_cfg["erx"]
            esleep = scenario_cfg["esleep"]
            elisten = scenario_cfg["elisten"]
            drate = scenario_cfg["data_rate"]

        radio_mod_name = "radio_wifi" if is_wifi else ("radio_subghz" if std == "LORA" else "radio_zigbee")
        radio_lines = [
            f"Radio Module of sensor {nid}",
            "------------------------------------------",
            f"current_radio_name:{radio_mod_name}",
            f"radio_standard:{std}",
            f"radio_my:{nid}",
            f"radio_channel:{ch}",
            "radio_network_id:1",
            f"radio_radius:{radius}",
            f"radio_etx:{etx}",
            f"radio_erx:{erx}",
            f"radio_esleep:{esleep}",
            f"radio_elisten:{elisten}",
            f"radio_data_rate:{drate}",
        ]
        if std == "LORA":
            radio_lines.extend([
                "spreading_factor:7",
                "code_rate:1",
            ])
        radio_lines.extend([
            "conso_tx_model:Classical (Tx)",
            "conso_rx_model:Classical (Rx)",
        ])
        with open(os.path.join(proj_dir, "config", "sensor_radios", node_fname), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(radio_lines) + "\n")

    return proj_dir


def simular_metricas_comparativas():
    """
    Ejecuta simulación discreta reproducible de 1 hora (3600 s, 360 ciclos por mote)
    alineada 1:1 con los parámetros configurados en CupCarbon (macProba, ackProba,
    topología de 8 motes en 3 saltos y modelos de consumo CC2530 vs CC1310)
    y genera los gráficos comparativos + mapa de topología de Pastaza.
    """
    rng = np.random.default_rng(2026)

    # Distancias reales desde el Gateway (ID 1)
    gw = NODES_BASE[0]
    distancias = {}
    for n in NODES_BASE:
        d = haversine_m(gw[4], gw[3], n[4], n[3])
        distancias[n[0]] = round(d, 1)

    # Topología de saltos hasta el Gateway:
    # Capa 1 (IDs 2,3,4): 1 salto; Capa 2 (IDs 5,6,7): 2 saltos; Capa 3 (IDs 8,9): 3 saltos
    hops_map = {2: 1, 3: 1, 4: 1, 5: 2, 6: 2, 7: 2, 8: 3, 9: 3}
    ciclos_por_mote = 360  # 1 paquete cada 10 s durante 3600 s

    def run_scenario(p_mac, p_ack, i_tx, i_rx, i_sleep, extra_idle_ms, max_retries=3):
        sent_total = 0
        delivered_total = 0
        collisions_total = 0
        per_tier = {1: [0, 0], 2: [0, 0], 3: [0, 0]}
        currents_ma = []

        for nid, hops in hops_map.items():
            t_tx_ms = 0.0
            t_rx_ms = 0.0
            for _ in range(ciclos_por_mote):
                sent_total += 1
                per_tier[hops][0] += 1
                ok = True
                for h in range(hops):
                    hop_success = False
                    for r in range(max_retries + 1):
                        # CCA / contención MAC
                        t_rx_ms += 10.0 + extra_idle_ms
                        if rng.random() > p_mac:
                            collisions_total += 1
                            t_rx_ms += 35.0 * (r + 1)  # backoff CSMA/CA
                            continue
                        # Transmisión de trama
                        t_tx_ms += 8.0
                        if rng.random() <= p_ack:
                            hop_success = True
                            break
                        else:
                            collisions_total += 1
                            t_rx_ms += 25.0
                    if not hop_success:
                        ok = False
                        break
                if ok:
                    delivered_total += 1
                    per_tier[hops][1] += 1

            # Tiempo total = 3,600,000 ms; nodos relay (capas 1 y 2) también escuchan reenvíos
            relay_rx_ms = 0.0 if hops == 3 else (28000.0 if hops == 2 else 62000.0)
            t_rx_total = min(3500000.0, t_rx_ms + relay_rx_ms)
            t_sleep = max(0.0, 3600000.0 - t_tx_ms - t_rx_total)
            i_avg = (t_tx_ms * i_tx + t_rx_total * i_rx + t_sleep * i_sleep) / 3600000.0
            currents_ma.append(i_avg)

        pdr_global = 100.0 * delivered_total / sent_total
        pdr_tiers = {k: round(100.0 * v[1] / v[0], 2) for k, v in per_tier.items()}
        return {
            "paquetes_enviados": sent_total,
            "paquetes_entregados": delivered_total,
            "pdr_global_pct": round(pdr_global, 2),
            "pdr_por_capa_pct": pdr_tiers,
            "colisiones_totales": int(collisions_total),
            "corriente_promedio_ma": round(float(np.mean(currents_ma)), 3),
            "corriente_max_relay_ma": round(float(np.max(currents_ma)), 3),
            "corriente_periferico_ma": round(float(np.mean(currents_ma[-2:])), 3),
        }

    # Escenario A (2.4 GHz + interferencia Wi-Fi): p_mac=0.45, p_ack=0.65, CC2530 (29 mA Tx, 20.5 mA Rx, 0.001 mA Sleep)
    # Con saturación Wi-Fi, cada intento sufre escucha inactiva prolongada (extra_idle_ms = 240 ms)
    res_a = run_scenario(p_mac=0.45, p_ack=0.65, i_tx=29.0, i_rx=20.5, i_sleep=0.001, extra_idle_ms=240.0)

    # Escenario B (915 MHz Sub-GHz + follaje húmedo): p_mac=0.95, p_ack=0.96, CC1310 (13.4 mA Tx, 5.5 mA Rx, 0.0007 mA Sleep)
    # Canal limpio sin Wi-Fi (extra_idle_ms = 6 ms)
    res_b = run_scenario(p_mac=0.95, p_ack=0.96, i_tx=13.4, i_rx=5.5, i_sleep=0.0007, extra_idle_ms=6.0)

    # =========================================================================
    # FIGURA 5: Métricas comparativas TIC (PDR, Colisiones, Corriente mA)
    # =========================================================================
    NAVY, CRIMSON, GREEN, AMBER = "#1B365D", "#C0392B", "#1E8449", "#D68910"
    fig, axes = plt.subplots(1, 3, figsize=(11.2, 4.1))
    fig.patch.set_facecolor("white")

    labels = ["Escenario A\n(2.4 GHz + Wi-Fi)", "Escenario B\n(915 MHz Sub-GHz)"]
    colors = [CRIMSON, GREEN]

    # (a) PDR Global y por capa
    ax = axes[0]
    vals_pdr = [res_a["pdr_global_pct"], res_b["pdr_global_pct"]]
    bars = ax.bar(labels, vals_pdr, color=colors, width=0.5, edgecolor=NAVY)
    ax.set_title("(a) Tasa de Entrega (PDR)")
    ax.set_ylabel("PDR (%)")
    ax.set_ylim(0, 115)
    for b, v in zip(bars, vals_pdr):
        ax.text(b.get_x() + b.get_width() / 2, v + 2.5, f"{v:.1f}%", ha="center", fontweight="bold", color=NAVY)

    # (b) Colisiones totales registradas
    ax = axes[1]
    vals_col = [res_a["colisiones_totales"], res_b["colisiones_totales"]]
    bars = ax.bar(labels, vals_col, color=colors, width=0.5, edgecolor=NAVY)
    ax.set_title("(b) Colisiones / Retransmisiones")
    ax.set_ylabel("Eventos registrados (1 hora)")
    ax.set_ylim(0, max(vals_col) * 1.22)
    for b, v in zip(bars, vals_col):
        ax.text(b.get_x() + b.get_width() / 2, v + max(vals_col) * 0.03, f"{v:,}", ha="center", fontweight="bold", color=NAVY)

    # (c) Consumo promedio de corriente (mA)
    ax = axes[2]
    vals_ma = [res_a["corriente_promedio_ma"], res_b["corriente_promedio_ma"]]
    bars = ax.bar(labels, vals_ma, color=colors, width=0.5, edgecolor=NAVY)
    ax.set_title("(c) Consumo de Corriente")
    ax.set_ylabel("Corriente promedio por nodo (mA)")
    ax.set_ylim(0, max(vals_ma) * 1.25)
    for b, v in zip(bars, vals_ma):
        ax.text(b.get_x() + b.get_width() / 2, v + max(vals_ma) * 0.03, f"{v:.2f} mA", ha="center", fontweight="bold", color=NAVY)

    plt.suptitle("Comparativa de Métricas TIC de Simulación (Topología Pastaza: 1 Gateway + 8 Motes, T = 3600 s)",
                 fontsize=11, fontweight="bold", color=NAVY, y=1.02)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig5_metricas_comparativas.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)

    # =========================================================================
    # FIGURA TOPOLOGÍA DE REFERENCIA (COORDENADAS REALES PASTAZA)
    # =========================================================================
    fig, ax = plt.subplots(figsize=(10.2, 4.8))
    fig.patch.set_facecolor("white")
    ax.set_facecolor("#F2F7F2")

    # Zona de planta industrial (izquierda) y lotes agrícolas (derecha)
    ax.axvspan(-78.0028, -77.9992, color="#FDEDEC", alpha=0.55, label="Entorno A: Planta Postcosecha (Interferencia Wi-Fi)")
    ax.axvspan(-77.9992, -77.9904, color="#E9F7EF", alpha=0.55, label="Entorno B: Lotes de Cultivo (Follaje húmedo HR >85%)")

    # Enlaces multi-salto
    edges = [(8, 5), (5, 2), (2, 1), (6, 3), (3, 1), (9, 7), (7, 4), (4, 1)]
    coord_map = {n[0]: (n[3], n[4]) for n in NODES_BASE}
    for u, v in edges:
        x1, y1 = coord_map[u]
        x2, y2 = coord_map[v]
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", color="#1E8449", lw=1.6, shrinkA=9, shrinkB=9))

    # Radio de interferencia Wi-Fi
    for nid, _, role, lon, lat, _, _ in WIFI_INTERFERERS:
        circ = patches.Circle((lon, lat), 0.0020, facecolor=CRIMSON, edgecolor=CRIMSON, alpha=0.14, ls="--", lw=1.2)
        ax.add_patch(circ)
        ax.scatter(lon, lat, marker="^", s=110, color=CRIMSON, edgecolor="black", zorder=6)
        ax.text(lon, lat - 0.00042, f"ID {nid}\nWi-Fi ERP", ha="center", va="top", fontsize=7.5, color=CRIMSON, fontweight="bold")

    # Nodos WSN
    for nid, dtype, role, lon, lat, _, capa in NODES_BASE:
        if dtype == 4:
            ax.scatter(lon, lat, marker="s", s=160, color=NAVY, edgecolor="black", zorder=7)
            ax.text(lon, lat + 0.00038, f"ID 1: Gateway TIC\n(0 m)", ha="center", va="bottom",
                    fontsize=8, fontweight="bold", color=NAVY,
                    bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor=NAVY, alpha=0.9))
        else:
            col = "#008080" if capa == 1 else ("#2E86C1" if capa == 2 else "#1E8449")
            ax.scatter(lon, lat, marker="o", s=115, color=col, edgecolor="black", zorder=6)
            ax.text(lon, lat + 0.00030, f"Mote {nid}\n({distancias[nid]:.0f} m)", ha="center", va="bottom",
                    fontsize=7.6, fontweight="bold", color="#1A202C")

    # Escala horizontal 1.2 km
    ax.annotate("", xy=(-77.99122, -1.4689), xytext=(-78.00200, -1.4689),
                arrowprops=dict(arrowstyle="<->", color=NAVY, lw=1.8))
    ax.text(-77.9966, -1.46875, "Distancia máxima en línea recta = 1.20 km (1,203 m)",
            ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=NAVY,
            bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor=NAVY))

    ax.set_xlim(-78.0028, -77.9904)
    ax.set_ylim(-1.4694, -1.4638)
    ax.xaxis.get_major_formatter().set_useOffset(False)
    ax.yaxis.get_major_formatter().set_useOffset(False)
    ax.set_xlabel("Longitud WGS84 (°O) — Provincia de Pastaza, Ecuador")
    ax.set_ylabel("Latitud WGS84 (°S)")
    ax.set_title("Topología Georreferenciada de la WSN en CupCarbon (Sector Agrícola Puyo, Pastaza)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2, fontsize=8.5, frameon=True)
    ax.grid(True, alpha=0.25, linestyle="--")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "fig_topologia_pastaza.png"), dpi=300, bbox_inches="tight")
    plt.close(fig)

    metrics = {
        "distancias_desde_gateway_m": distancias,
        "escenario_A_24GHz": res_a,
        "escenario_B_915MHz": res_b,
    }
    with open(os.path.join(BASE_DIR, "metricas_simulacion.json"), "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)
    return metrics


if __name__ == "__main__":
    cfg_a = {
        "radio_standard": "ZIGBEE",
        "channel": 11,
        "radio_radius": 450.0,
        "etx": 0.000087,
        "erx": 0.0000615,
        "esleep": 0.000000003,
        "elisten": 0.0000615,
        "data_rate": 250000,
        "macproba": 0.45,
        "ackproba": 0.65,
        "include_wifi": True,
    }
    cfg_b = {
        "radio_standard": "LORA",
        "channel": 1,
        "radio_radius": 650.0,
        "etx": 0.0000402,
        "erx": 0.0000165,
        "esleep": 0.0000000021,
        "elisten": 0.0000165,
        "data_rate": 40000,
        "macproba": 0.95,
        "ackproba": 0.96,
        "include_wifi": False,
    }

    p_a = crear_proyecto_cupcarbon("CupCarbon_Escenario_A_24GHz", cfg_a)
    p_b = crear_proyecto_cupcarbon("CupCarbon_Escenario_B_915MHz", cfg_b)
    metrics = simular_metricas_comparativas()
    print("Proyectos creados en:")
    print(" -", p_a)
    print(" -", p_b)
    print("\n=== METRICAS COMPARATIVAS ===")
    print(json.dumps(metrics, indent=2, ensure_ascii=False))
