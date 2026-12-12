# Diseño de Infraestructura TIC y Conectividad Inalámbrica para Smart Farming (Pastaza)

**Universidad Estatal Amazónica (UEA)** — Carrera de Tecnologías de la Información  
**Asignatura:** Redes Inalámbricas de Sensores (`UEA-L-UFPTI-010`) — Semana 3  
**Estándar analizado:** IEEE 802.15.4 (2.4 GHz vs. Sub-GHz 915 MHz)  
**Docente:** Ing. Lenin Patricio Ochoa Carrión, Mg.  
**Periodo lectivo:** 2026-2027  

---

## Estructura del Repositorio

```text
Proyecto_SmartFarming_Pastaza/
├── CupCarbon_Escenario_A_24GHz/      # Simulación CupCarbon: 2.4 GHz (ZigBee Ch 11) + 2 interferentes Wi-Fi 802.11b
│   ├── CupCarbon_Escenario_A_24GHz.cup
│   ├── config/                       # Nodos (Gateway + 8 motes + 2 Wi-Fi), radios y simulationParams.cfg
│   └── scripts/                      # Firmware SenScript (.csc) documentado
├── CupCarbon_Escenario_B_915MHz/     # Simulación CupCarbon: Sub-GHz 915 MHz + pérdidas por follaje húmedo
│   ├── CupCarbon_Escenario_B_915MHz.cup
│   ├── config/                       # Nodos (Gateway + 8 motes hasta 1.20 km), radios Sub-GHz y simulación
│   └── scripts/                      # Firmware SenScript (.csc) con Duty Cycling y multi-salto
├── scripts_analisis/                 # Scripts Python para cálculos analíticos, gráficos 300 DPI e informe
│   ├── bloque1_bloque2_analisis.py
│   ├── generar_proyectos_cupcarbon.py
│   └── generar_informe.py
├── figuras/                          # Gráficas técnicas (300 DPI) y capturas reales de CupCarbon sobre Pastaza
├── plantilla_uea/                    # Recursos gráficos de la plantilla oficial UEA
├── resultados_analiticos.json        # Resultados verificados de FSPL, Fresnel, follaje y MAC
├── metricas_simulacion.json          # Métricas comparativas (PDR, colisiones, corriente mA)
├── Informe_Semana3_SmartFarming_UEA.docx
└── Informe_Semana3_SmartFarming_UEA.pdf
```

## Resultados Clave

| Dimensión Técnica | Banda 2.4 GHz (Escenario A) | Sub-GHz 915 MHz (Escenario B) |
| :--- | :---: | :---: |
| **Canales limpios frente a Wi-Fi (1, 6, 11)** | Ch 15, 20, **25 y 26** | Libre de interferencia Wi-Fi |
| **FSPL a 1.2 km (Friis)** | 101.64 dB | **93.26 dB** (-8.38 dB) |
| **1.ª Zona de Fresnel (`r₁` / 60%)** | 6.12 m / 3.67 m | 9.91 m / 5.95 m |
| **Atenuación follaje húmedo (100 m, HR > 85%)** | 29.08 dB | **20.65 dB** (-8.43 dB) |
| **Margen de enlace a 1.2 km** | -21.91 dB (Inviable) | **+10.39 dB** (Óptimo a 10 dBm) |
| **PDR global simulada (`T = 3600 s`)** | 59.27 % | **99.97 %** |
| **Colisiones / retransmisiones** | 8,329 | **498** (-94.0 %) |
| **Corriente promedio por nodo** | 2.702 mA (~31 días) | **0.094 mA** (~2.4 años) |

## Cómo ejecutar las simulaciones en CupCarbon

1. Abrir **CupCarbon v. Klaines 8.3** (Java 17+).
2. Ir a **Project → Open Project** y abrir:
   - `CupCarbon_Escenario_A_24GHz/CupCarbon_Escenario_A_24GHz.cup`
   - `CupCarbon_Escenario_B_915MHz/CupCarbon_Escenario_B_915MHz.cup`
3. Presionar **Run Simulation (▶)** para visualizar la topología georreferenciada en Pastaza (Puyo) y el enrutamiento multi-salto con *Duty Cycling*.
