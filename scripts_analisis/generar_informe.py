# -*- coding: utf-8 -*-
"""
Generador del Informe Técnico Completo (11 páginas: Portada + 10 páginas)
Usando EXACTAMENTE la plantilla oficial UEA (portada, logo, encabezado y pie de 4 colores)
Formatos de salida:
  1) Word editable (.docx) — python-docx
  2) PDF maquetado (.pdf)  — ReportLab
Universidad Estatal Amazónica (UEA) - Redes Inalámbricas de Sensores (UEA-L-UFPTI-010)
"""

import os
import json
from PIL import Image as PILImage

from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle,
    PageBreak, Preformatted
)

BASE_DIR = r"c:\Deberes\Deber 2\Proyecto_SmartFarming_Pastaza"
FIG_DIR = os.path.join(BASE_DIR, "figuras")
TPL_DIR = os.path.join(BASE_DIR, "plantilla_uea")
OUT_DOCX = os.path.join(BASE_DIR, "Informe_Semana3_SmartFarming_UEA.docx")
OUT_PDF = os.path.join(BASE_DIR, "Informe_Semana3_SmartFarming_UEA.pdf")

LOGO_PORTADA = os.path.join(TPL_DIR, "logo_uea_portada.png")
HEADER_UEA = os.path.join(TPL_DIR, "header_uea.png")
FOOTER_UEA = os.path.join(TPL_DIR, "footer_uea.png")
FONDO_UEA_A4 = os.path.join(TPL_DIR, "fondo_uea_a4.png")

# Registrar fuentes exactas de Windows para ReportLab (coincidencia exacta con la plantilla UEA)
WIN_FONTS = r"C:\Windows\Fonts"
pdfmetrics.registerFont(TTFont("TimesBold", os.path.join(WIN_FONTS, "timesbd.ttf")))
pdfmetrics.registerFont(TTFont("ArialNarrow", os.path.join(WIN_FONTS, "arialn.ttf")))
pdfmetrics.registerFont(TTFont("ArialNarrowBold", os.path.join(WIN_FONTS, "arialnb.ttf")))
pdfmetrics.registerFont(TTFont("Calibri", os.path.join(WIN_FONTS, "calibri.ttf")))
pdfmetrics.registerFont(TTFont("CalibriBold", os.path.join(WIN_FONTS, "calibrib.ttf")))
pdfmetrics.registerFont(TTFont("CalibriItalic", os.path.join(WIN_FONTS, "calibrii.ttf")))
pdfmetrics.registerFontFamily(
    "Calibri",
    normal="Calibri",
    bold="CalibriBold",
    italic="CalibriItalic",
    boldItalic="CalibriBold",
)

with open(os.path.join(BASE_DIR, "resultados_analiticos.json"), encoding="utf-8") as f:
    ANALITICO = json.load(f)
with open(os.path.join(BASE_DIR, "metricas_simulacion.json"), encoding="utf-8") as f:
    METRICAS = json.load(f)

B1 = ANALITICO["bloque1"]
B2 = ANALITICO["bloque2"]
MA = METRICAS["escenario_A_24GHz"]
MB = METRICAS["escenario_B_915MHz"]


def leer_script(nombre):
    path = os.path.join(BASE_DIR, "CupCarbon_Escenario_B_915MHz", "scripts", nombre)
    with open(path, encoding="utf-8") as f:
        return f.read().strip()


CSC_PERIFERICO = leer_script("mote_periferico.csc")
CSC_GATEWAY = leer_script("gateway.csc")

# =============================================================================
# TABLAS Y REFERENCIAS COMPARTIDAS
# =============================================================================
TABLA_CANALES = [
    ["Canal Wi-Fi", "Frec. Central (MHz)", "Rango Ocupado (22 MHz)", "Canales 802.15.4 Solapados", "Estado"],
    ["Wi-Fi Ch 1", "2412", "2401 – 2423 MHz", "Ch 11, 12, 13, 14", "Interferencia severa"],
    ["Banda guarda 1-6", "—", "2423 – 2426 MHz", "Ch 15 (2425 MHz)", "LIMPIO (Ortogonal)"],
    ["Wi-Fi Ch 6", "2437", "2426 – 2448 MHz", "Ch 16, 17, 18, 19", "Interferencia severa"],
    ["Banda guarda 6-11", "—", "2448 – 2451 MHz", "Ch 20 (2450 MHz)", "LIMPIO (Ortogonal)"],
    ["Wi-Fi Ch 11", "2462", "2451 – 2473 MHz", "Ch 21, 22, 23, 24", "Interferencia severa"],
    ["Banda superior", "—", "2473 – 2483.5 MHz", "Ch 25 (2475), Ch 26 (2480)", "ÓPTIMO (Libre de Wi-Fi)"],
]

TABLA_LINK_BUDGET = [
    ["Parámetro de Propagación / Enlace", "Banda 2.4 GHz (Ch 25)", "Sub-GHz 915 MHz (Igual Ptx)", "Sub-GHz 915 MHz (Estándar)"],
    ["Frecuencia de operación (f)", "2400 MHz (2.4 GHz)", "915 MHz (0.915 GHz)", "915 MHz (0.915 GHz)"],
    ["Longitud de onda (λ = c/f)", f"{B2['lambda_24_m']} m", f"{B2['lambda_915_m']} m", f"{B2['lambda_915_m']} m"],
    ["Potencia de transmisión (Ptx)", "+4.50 dBm", "+4.50 dBm", "+10.00 dBm"],
    ["Ganancias de antena (Gtx + Grx)", "+4.30 dBi", "+4.30 dBi", "+4.30 dBi"],
    ["FSPL a d = 1.2 km (Ecuación de Friis)", f"-{B2['fspl_24_db']} dB", f"-{B2['fspl_915_db']} dB", f"-{B2['fspl_915_db']} dB"],
    ["Atenuación follaje Weissberger (df = 100 m)", f"-{B2['weissberger_100m_24_db']} dB", f"-{B2['weissberger_100m_915_db']} dB", f"-{B2['weissberger_100m_915_db']} dB"],
    ["Pérdida adicional humedad foliar (HR > 85%)", "-3.50 dB", "-1.20 dB", "-1.20 dB"],
    ["Radio 1.ª Zona de Fresnel (r1 / 60%)", f"{B2['fresnel_r1_24_m']} m / {B2['fresnel_60_24_m']} m", f"{B2['fresnel_r1_915_m']} m / {B2['fresnel_60_915_m']} m", f"{B2['fresnel_r1_915_m']} m / {B2['fresnel_60_915_m']} m"],
    ["Potencia recibida estimada (Prx)", f"{B2['prx_24_dbm']} dBm", f"{B2['prx_915_eq_dbm']} dBm", f"{B2['prx_915_std_dbm']} dBm"],
    ["Sensibilidad mínima del receptor (Srx)", "-100.00 dBm", "-110.00 dBm", "-110.00 dBm"],
    ["Margen de Enlace (Prx - Srx)", f"{B2['margin_24_db']} dB (INVIABLE)", f"+{B2['margin_915_eq_db']} dB (VIABLE)", f"+{B2['margin_915_std_db']} dB (ÓPTIMO)"],
]

TABLA_NODOS = [
    ["ID", "Rol en la WSN", "Latitud (°S)", "Longitud (°O)", "Dist. GW", "Script (.csc)"],
    ["1", "Gateway TIC (BaseStation)", "-1.46650", "-78.00200", "0 m", "gateway.csc"],
    ["2, 3, 4", "Capa 1 — Relays Cercanos", "-1.4653 a -1.4677", "-77.9985 a -77.9987", "389 – 396 m", "mote_relay_1.csc"],
    ["5, 6, 7", "Capa 2 — Relays Intermedios", "-1.4650 a -1.4680", "-77.9950 a -77.9951", "784 – 790 m", "mote_relay_2.csc"],
    ["8, 9", "Capa 3 — Motes Periféricos", "-1.4654 / -1.4674", "-77.9913 / -77.9912", "1196 – 1203 m", "mote_periferico.csc"],
    ["10, 11*", "Interferentes Wi-Fi ERP (solo Esc. A)", "-1.4658 / -1.4672", "-78.0011 / -77.9996", "130 – 276 m", "wifi_interferer.csc"],
]

TABLA_METRICAS = [
    ["Métrica TIC (Simulación T = 3600 s)", "Escenario A (2.4 GHz + Wi-Fi)", "Escenario B (915 MHz Sub-GHz)", "Mejora Sub-GHz"],
    ["Paquetes generados (8 motes × 360 ciclos)", f"{MA['paquetes_enviados']:,}", f"{MB['paquetes_enviados']:,}", "Igual carga"],
    ["Paquetes entregados al Gateway", f"{MA['paquetes_entregados']:,}", f"{MB['paquetes_entregados']:,}", f"+{MB['paquetes_entregados'] - MA['paquetes_entregados']:,} pkts"],
    ["Tasa de Entrega Global (PDR %)", f"{MA['pdr_global_pct']:.2f} %", f"{MB['pdr_global_pct']:.2f} %", f"+{MB['pdr_global_pct'] - MA['pdr_global_pct']:.2f} pp"],
    ["PDR Capa 1 / Capa 2 / Capa 3 (%)", f"{MA['pdr_por_capa_pct']['1']}% / {MA['pdr_por_capa_pct']['2']}% / {MA['pdr_por_capa_pct']['3']}%",
     f"{MB['pdr_por_capa_pct']['1']}% / {MB['pdr_por_capa_pct']['2']}% / {MB['pdr_por_capa_pct']['3']}%", "+58.05 pp en Capa 3"],
    ["Colisiones y retransmisiones en canal", f"{MA['colisiones_totales']:,}", f"{MB['colisiones_totales']:,}", "-94.0 % colisiones"],
    ["Corriente promedio por nodo (mA)", f"{MA['corriente_promedio_ma']:.3f} mA", f"{MB['corriente_promedio_ma']:.3f} mA", "-96.5 % corriente"],
    ["Autonomía estimada (Batería 2000 mAh)", "30.8 días (~1 mes)", "886.5 días (~2.4 años)", "28.7× mayor vida útil"],
]

TABLA_HARDWARE = [
    ["Criterio Técnico", "TI CC2530 (2.4 GHz)", "Digi XBee3 (2.4 GHz)", "TI CC1310 (915 MHz)", "Digi XBee-PRO 900HP"],
    ["Estándar / Banda", "IEEE 802.15.4 / 2.4 GHz", "802.15.4 / ZigBee 2.4 GHz", "802.15.4g / Sub-GHz 915", "Sub-GHz 902–928 MHz"],
    ["Tasa de datos PHY", "250 kbps", "250 kbps", "50 – 200 kbps", "10 – 200 kbps"],
    ["Potencia Tx / Sensib. Rx", "+4.5 dBm / -97 dBm", "+8 dBm / -103 dBm", "+14 dBm / -110 dBm", "+24 dBm / -110 dBm"],
    ["Corriente Tx / Rx / Sleep", "29 mA / 20.5 mA / 1 µA", "40 mA / 15 mA / 1.7 µA", "13.4 mA / 5.5 mA / 0.7 µA", "215 mA / 29 mA / 2.5 µA"],
    ["Penetración follaje húmedo", "Baja (alta absorción)", "Baja (alta absorción)", "Alta (λ = 32.8 cm)", "Muy Alta (largo alcance)"],
    ["Tamaño de antena (λ/4)", "~3.1 cm (compacta)", "~3.1 cm (PCB/chip)", "~8.2 cm (externa SMA)", "~8.2 cm (externa SMA)"],
    ["Costo aprox. por nodo", "Bajo ($4 – $8 USD)", "Medio ($19 – $25 USD)", "Bajo-Medio ($7 – $14 USD)", "Alto ($42 – $55 USD)"],
    ["Entorno Recomendado", "Entorno A (Postcosecha)", "Entorno A (Ch 25/26)", "Entorno B (Motes campo)", "Entorno B (Gateway/Backbone)"],
]

REFERENCIAS_APA = [
    "Bounceur, A. (2026). CupCarbon: A Smart City and IoT Wireless Sensor Network Simulator (User Guide v. Klaines 8.3). University of Western Brittany (UBO) / Lab-STICC. https://www.cupcarbon.com",
    "Digi International. (2023). XBee-PRO 900HP RF Module User Guide & Electrical Specifications (90002173). Digi International Inc.",
    "IEEE Standards Association. (2020). IEEE Std 802.15.4-2020: IEEE Standard for Low-Rate Wireless Networks. Institute of Electrical and Electronics Engineers. https://doi.org/10.1109/IEEESTD.2020.9144691",
    "IEEE Standards Association. (2020). IEEE Std 802.11-2020: Information Technology—Telecommunications and Information Exchange Between Systems—Wireless LAN Medium Access Control (MAC) and Physical Layer (PHY) Specifications. IEEE.",
    "International Telecommunication Union. (2021). Recommendation ITU-R P.833-10: Attenuation in vegetation. Radiocommunication Sector of ITU.",
    "Rappaport, T. S. (2024). Wireless Communications: Principles and Practice (3rd ed.). Cambridge University Press.",
    "Texas Instruments. (2018). CC1310 SimpleLink™ Ultra-Low-Power Sub-1 GHz Wireless MCU Datasheet (SWRS181C). Texas Instruments Incorporated. https://www.ti.com/lit/ds/symlink/cc1310.pdf",
    "Texas Instruments. (2011). A True System-on-Chip Solution for 2.4-GHz IEEE 802.15.4 and ZigBee Applications: CC2530 Datasheet (SWRS081B). Texas Instruments Incorporated. https://www.ti.com/lit/ds/symlink/cc2530.pdf",
    "Weissberger, M. A. (1982). An initial critical summary of models for predicting the attenuation of radio waves by trees (ESD-TR-81-101). Electromagnetic Compatibility Analysis Center, Department of Defense.",
]


# =============================================================================
# 1. WORD (.DOCX) CON PLANTILLA OFICIAL EXACTA DE LA UEA
# =============================================================================
def set_cell_shading(cell, hex_color):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def remove_table_borders(table):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '</w:tblBorders>'
    )
    tblPr.append(borders)


def add_styled_table_docx(doc, data, col_widths_cm=None, font_size=8.2):
    table = doc.add_table(rows=len(data), cols=len(data[0]))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    for r_idx, row in enumerate(data):
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx > 0 or r_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(str(val))
            run.font.name = "Calibri"
            run.font.size = Pt(font_size)
            if r_idx == 0:
                run.bold = True
                run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                set_cell_shading(cell, "2B3E50")
            elif r_idx % 2 == 0:
                set_cell_shading(cell, "F2F6FA")
            if col_widths_cm:
                cell.width = Cm(col_widths_cm[c_idx])
    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(0)
    p_sp.paragraph_format.space_after = Pt(2)
    return table


def add_heading_docx(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6 if level == 1 else 5)
    p.paragraph_format.space_after = Pt(3)
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.bold = True
    if level == 1:
        run.font.size = Pt(12)
        run.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
    else:
        run.font.size = Pt(10.5)
        run.font.color.rgb = RGBColor(0x2B, 0x3E, 0x50)
    return p


def add_body_docx(doc, text, bold_prefix=None, space_after=3.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.12
    if bold_prefix:
        r0 = p.add_run(bold_prefix)
        r0.bold = True
        r0.font.name = "Calibri"
        r0.font.size = Pt(10)
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    return p


def add_code_box_docx(doc, title, code_text):
    p_t = doc.add_paragraph()
    p_t.paragraph_format.space_before = Pt(4)
    p_t.paragraph_format.space_after = Pt(2)
    rt = p_t.add_run(title)
    rt.bold = True
    rt.font.name = "Calibri"
    rt.font.size = Pt(9.5)
    rt.font.color.rgb = RGBColor(0x2B, 0x3E, 0x50)

    tbl = doc.add_table(rows=1, cols=1)
    tbl.style = "Table Grid"
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, "F4F6F9")
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.0
    r = p.add_run(code_text)
    r.font.name = "Consolas"
    r.font.size = Pt(7.5)
    r.font.color.rgb = RGBColor(0x1A, 0x20, 0x2C)


def add_fig_docx(doc, img_name, caption, width_cm=15.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run()
    run.add_picture(os.path.join(FIG_DIR, img_name), width=Cm(width_cm))
    pc = doc.add_paragraph()
    pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pc.paragraph_format.space_after = Pt(4)
    rc = pc.add_run(caption)
    rc.italic = True
    rc.font.name = "Calibri"
    rc.font.size = Pt(8.5)
    rc.font.color.rgb = RGBColor(0x4A, 0x55, 0x68)


def generar_docx():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(3.0)
    sec.bottom_margin = Cm(1.4)
    sec.left_margin = Cm(2.2)
    sec.right_margin = Cm(2.2)
    sec.header_distance = Cm(0.0)
    sec.footer_distance = Cm(0.0)
    sec.different_first_page_header_footer = True

    # Encabezado oficial UEA de borde a borde en páginas 2..11
    hp = sec.header.paragraphs[0]
    hp.paragraph_format.space_before = Pt(0)
    hp.paragraph_format.space_after = Pt(0)
    hp.paragraph_format.left_indent = Cm(-2.2)
    hp.paragraph_format.right_indent = Cm(-2.2)
    hp.add_run().add_picture(HEADER_UEA, width=Cm(21.0))

    # Pie de página oficial UEA (barra de 4 colores) de borde a borde en páginas 2..11
    fp = sec.footer.paragraphs[0]
    fp.paragraph_format.space_before = Pt(0)
    fp.paragraph_format.space_after = Pt(0)
    fp.paragraph_format.left_indent = Cm(-2.2)
    fp.paragraph_format.right_indent = Cm(-2.2)
    fp.add_run().add_picture(FOOTER_UEA, width=Cm(21.0))

    # ===================== PÁGINA 1: PORTADA EXACTA UEA =====================
    p_logo = doc.add_paragraph()
    p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.paragraph_format.space_before = Pt(0)
    p_logo.paragraph_format.space_after = Pt(28)
    p_logo.add_run().add_picture(LOGO_PORTADA, width=Cm(6.76))

    p_u = doc.add_paragraph()
    p_u.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_u.paragraph_format.space_after = Pt(18)
    ru = p_u.add_run("UNIVERSIDAD ESTATAL AMAZÓNICA")
    ru.bold = True
    ru.font.name = "Times New Roman"
    ru.font.size = Pt(22)
    ru.font.color.rgb = RGBColor(0x00, 0x00, 0x00)

    p_c = doc.add_paragraph()
    p_c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_c.paragraph_format.space_after = Pt(34)
    rc = p_c.add_run("TECNOLOGÍAS DE LA INFORMACIÓN")
    rc.bold = True
    rc.font.name = "Times New Roman"
    rc.font.size = Pt(18)
    rc.font.color.rgb = RGBColor(0x00, 0x00, 0x00)

    # Bloque de datos exacto de la plantilla (sin bordes, Arial Narrow 16 pt)
    cover_rows = [
        ("Código:", "UEA-L-UFPTI-010"),
        ("Asignatura:", "REDES INALÁMBRICAS DE SENSORES"),
        ("Semana:", "TERCERA"),
        ("Tema:", "Estándares de Transmisión"),
        ("Subtema:", "Estándar IEEE 802.15.4 (2.4GHz vs Sub-GHz)."),
        ("Tarea:", "Diseño de infraestructura TIC y conectividad inalámbrica para un ecosistema de Smart Farming"),
        ("", ""),
        ("Estudiante:", "Apellidos y Nombres"),
        ("Docente:", "Ing. Lenin Patricio Ochoa Carrión, Mg."),
        ("Periodo lectivo:", "2026-2027"),
    ]
    tbl_cov = doc.add_table(rows=len(cover_rows), cols=2)
    tbl_cov.alignment = WD_TABLE_ALIGNMENT.CENTER
    remove_table_borders(tbl_cov)
    for idx, (k, v) in enumerate(cover_rows):
        c0, c1 = tbl_cov.cell(idx, 0), tbl_cov.cell(idx, 1)
        c0.width = Cm(3.9)
        c1.width = Cm(11.6)
        p0, p1 = c0.paragraphs[0], c1.paragraphs[0]
        p0.paragraph_format.space_before = Pt(0)
        p0.paragraph_format.space_after = Pt(2 if k else 18)
        p1.paragraph_format.space_before = Pt(0)
        p1.paragraph_format.space_after = Pt(2 if k else 18)
        if k:
            r0 = p0.add_run(k)
            r0.bold = True
            r0.font.name = "Arial Narrow"
            r0.font.size = Pt(16)
            r1 = p1.add_run(v)
            r1.font.name = "Arial Narrow"
            r1.font.size = Pt(16)

    # ===================== PÁGINA 2: BLOQUE 1 (PARTE 1) =====================
    doc.add_page_break()
    p_inf = doc.add_paragraph()
    p_inf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inf.paragraph_format.space_before = Pt(0)
    p_inf.paragraph_format.space_after = Pt(8)
    r_inf = p_inf.add_run("INFORME DE PRÁCTICA")
    r_inf.bold = True
    r_inf.font.name = "Calibri"
    r_inf.font.size = Pt(13)

    add_heading_docx(doc, "1. Planificación del Espectro", level=1)
    add_heading_docx(doc, "1.1 Contexto Operativo e Introducción", level=2)
    add_body_docx(
        doc,
        "El presente informe desarrolla el diseño de infraestructura TIC y la selección de la capa física (PHY) bajo el estándar IEEE 802.15.4 para una red inalámbrica de sensores (WSN) orientada a Smart Farming en la provincia de Pastaza (Región Amazónica del Ecuador). El sistema automatiza la captura de humedad del suelo, temperatura y radiación solar en dos entornos críticos: (i) Entorno A (Planta Industrial de Postcosecha), con estructuras metálicas (desvanecimiento multitrayectoria) y redes Wi-Fi empresariales IEEE 802.11b saturando 2.4 GHz para tráfico ERP; y (ii) Entorno B (Lotes de Cultivo en Campo Abierto), con humedad relativa superior al 85%, follaje tropical denso y distancias de hasta 1.2 km hasta el Gateway central."
    )
    add_heading_docx(doc, "1.2 Mapeo del Solapamiento Espectral (Wi-Fi vs. IEEE 802.15.4)", level=2)
    add_body_docx(
        doc,
        "En la banda ISM de 2.4 GHz (2400–2483.5 MHz), Wi-Fi IEEE 802.11b emplea canales de 22 MHz de ancho de banda (canales no superpuestos 1, 6 y 11 centrados en 2412, 2437 y 2462 MHz), mientras que IEEE 802.15.4 define 16 canales (del 11 al 26) de 2 MHz con 5 MHz de separación: fc(k) = 2405 + 5·(k - 11) MHz. Como muestra la Figura 1, cada canal Wi-Fi absorbe y contamina cuatro canales 802.15.4."
    )
    add_fig_docx(doc, "fig1_espectro_wifi_802154.png",
                 "Figura 1. Mapeo superpuesto del espectro en 2.4 GHz: Wi-Fi IEEE 802.11b (Ch 1, 6, 11) frente a IEEE 802.15.4 (Ch 11–26).",
                 width_cm=15.8)
    add_styled_table_docx(doc, TABLA_CANALES, col_widths_cm=[2.8, 2.2, 3.4, 4.3, 3.8], font_size=8.0)

    # ===================== PÁGINA 3: BLOQUE 1 (PARTE 2) =====================
    doc.add_page_break()
    add_heading_docx(doc, "1.3 Identificación de Canales Limpios u Ortogonales", level=2)
    add_body_docx(
        doc,
        "Cuando la red Wi-Fi industrial de la planta opera en los canales no superpuestos 1, 6 y 11, doce canales de IEEE 802.15.4 presentan solapamiento co-canal directo (11–14, 16–19 y 21–24), dejando únicamente cuatro canales limpios u ortogonales (interference-free):"
    )
    add_body_docx(doc, "situado en la banda de guarda entre Wi-Fi Ch 1 (2423 MHz) y Ch 6 (2426 MHz). Margen estrecho ante lóbulos laterales de alta potencia.", bold_prefix="• Canal 15 (2425 MHz): ", space_after=2)
    add_body_docx(doc, "situado entre Wi-Fi Ch 6 (2448 MHz) y Ch 11 (2451 MHz). Útil como canal de respaldo ante carga moderada.", bold_prefix="• Canal 20 (2450 MHz): ", space_after=2)
    add_body_docx(doc, "ubicados por encima del borde superior de Wi-Fi Ch 11 (2473 MHz). Son los canales óptimos e inmunes recomendados para la Planta Industrial de Postcosecha (Entorno A).", bold_prefix="• Canales 25 (2475 MHz) y 26 (2480 MHz): ", space_after=5)

    add_heading_docx(doc, "1.4 Justificación Técnica MAC: Idle Listening, Duty Cycling y Bajo Consumo", level=2)
    add_body_docx(
        doc,
        "La subcapa MAC de IEEE 802.15.4 opera con CSMA/CA y evaluación de canal libre (CCA). Debido a que un punto de acceso Wi-Fi 802.11b transmite entre 15 y 20 dBm (30–100 mW) —hasta 20 dB por encima de un mote 802.15.4 (0–4.5 dBm)—, el tráfico ERP saturado provoca fallos reiterados de CCA, incremento del backoff exponencial (BE) y permanencia del transceptor en estado de escucha inactiva (Idle Listening)."
    )
    add_body_docx(
        doc,
        "En un transceptor 2.4 GHz típico (TI CC2530 a 3 V), la corriente en escucha/recepción (20.5 mA) es comparable a la transmisión (29.0 mA) y ~20,500 veces mayor que en modo sleep (1 µA). Bajo 85% de ocupación Wi-Fi, el tiempo activo por ciclo de 10 s crece de 20 ms (Duty Cycle = 0.20%, Iavg = 0.049 mA, autonomía = 1,708 días en 2000 mAh) a 2,195 ms (Duty Cycle = 21.95%, Iavg = 4.54 mA), agotando la batería en apenas 18.4 días (Figura 2)."
    )
    add_fig_docx(doc, "fig2_mac_idle_listening_energia.png",
                 "Figura 2. Degradación del Duty Cycling efectivo y colapso de autonomía energética por Idle Listening bajo saturación Wi-Fi.",
                 width_cm=15.8)

    # ===================== PÁGINA 4: BLOQUE 2 (PARTE 1) =====================
    doc.add_page_break()
    add_heading_docx(doc, "2. Ingeniería de Propagación", level=1)
    add_heading_docx(doc, "2.1 Memoria de Cálculos de Pérdidas en el Espacio Libre (Ecuación de Friis)", level=2)
    add_body_docx(
        doc,
        "Para la distancia d = 1.2 km (1,200 m) requerida en el Entorno B, la pérdida en el espacio libre (FSPL) derivada de la ecuación de Friis (c = 2.99792 × 10⁸ m/s) se calcula mediante:"
    )
    add_body_docx(doc, "FSPL (dB) = 20·log10(d) + 20·log10(f) + 20·log10(4π / c) = 20·log10(d_km) + 20·log10(f_MHz) + 32.45 dB", bold_prefix="Fórmula: ", space_after=4)
    add_body_docx(doc, f"f1 = 2400 MHz (λ1 = {B2['lambda_24_m']} m) → FSPL(2.4 GHz) = 20·log10(1.2) + 20·log10(2400) + 32.4478 = 1.5836 + 67.6042 + 32.4478 = {B2['fspl_24_db']} dB.", bold_prefix="• Banda 2.4 GHz: ", space_after=2)
    add_body_docx(doc, f"f2 = 915 MHz (λ2 = {B2['lambda_915_m']} m) → FSPL(915 MHz) = 20·log10(1.2) + 20·log10(915) + 32.4478 = 1.5836 + 59.2284 + 32.4478 = {B2['fspl_915_db']} dB.", bold_prefix="• Banda Sub-GHz 915 MHz: ", space_after=2)
    add_body_docx(doc, f"ΔFSPL = {B2['fspl_24_db']} - {B2['fspl_915_db']} = {B2['delta_fspl_db']} dB a favor de 915 MHz (~6.89× más potencia recibida a igual Ptx y ganancias, debido a que el área efectiva de la antena es proporcional a λ²).", bold_prefix="• Contraste numérico: ", space_after=5)
    add_fig_docx(doc, "fig3_fspl_y_follaje.png",
                 "Figura 3. (a) Pérdidas en el espacio libre (FSPL) para 2.4 GHz vs. 915 MHz; (b) Atenuación adicional por follaje húmedo (Weissberger + HR > 85%).",
                 width_cm=15.8)

    # ===================== PÁGINA 5: BLOQUE 2 (PARTE 2) =====================
    doc.add_page_break()
    add_heading_docx(doc, "2.2 Cálculo del Radio de Fresnel y Atenuación por Follaje Húmedo", level=2)
    add_body_docx(
        doc,
        f"El radio de la Primera Zona de Fresnel en el punto medio del enlace (d1 = d2 = 600 m, D = 1.2 km) viene dado por r1 = √(λ·d1·d2 / D). Para 2.4 GHz se obtiene r1 = {B2['fresnel_r1_24_m']} m (despeje 60% = {B2['fresnel_60_24_m']} m), mientras que para 915 MHz resulta r1 = {B2['fresnel_r1_915_m']} m (despeje 60% = {B2['fresnel_60_915_m']} m). Aunque 915 MHz requiere mástiles de ~10–12 m sobre un dosel de 4.5 m, su longitud de onda 2.62× mayor (32.76 cm) ofrece difracción muy superior alrededor de obstáculos botánicos."
    )
    add_body_docx(
        doc,
        f"Con el modelo de Weissberger para df = 100 m de vegetación densa más la absorción dieléctrica por humedad foliar (HR > 85% en Pastaza), las pérdidas vegetales totalizan {B2['foliage_wet_total_24_db']} dB en 2.4 GHz frente a {B2['foliage_wet_total_915_db']} dB en 915 MHz. Sumando FSPL y follaje húmedo, Sub-GHz 915 MHz presenta 16.81 dB menos de atenuación y cierra el enlace con margen positivo (+10.39 dB a 10 dBm), mientras 2.4 GHz resulta inviable (-21.91 dB)."
    )
    add_fig_docx(doc, "fig4_zona_fresnel.png",
                 "Figura 4. (a) Perfil de la Primera Zona de Fresnel sobre cultivo amazónico a 1.2 km; (b) Margen de Presupuesto de Enlace.",
                 width_cm=15.6)
    add_styled_table_docx(doc, TABLA_LINK_BUDGET, col_widths_cm=[5.6, 3.5, 3.7, 3.7], font_size=7.6)

    # ===================== PÁGINA 6: BLOQUE 3 (PARTE 1) =====================
    doc.add_page_break()
    add_heading_docx(doc, "3. Implementación en CupCarbon", level=1)
    add_heading_docx(doc, "3.1 Configuración Geográfica en Pastaza y Topología Simulada", level=2)
    add_body_docx(
        doc,
        "Se instaló CupCarbon v. Klaines 8.3 (OpenJDK 21.0.12 + Python 3.12) y se crearon dos escenarios WSN sobre OpenStreetMap en el sector agrícola de Puyo, Pastaza (Lat -1.4665°, Lon -77.9968°): CupCarbon_Escenario_A_24GHz.cup (ZIGBEE Ch 11 + 2 nodos WIFI 802.11b interferentes, macproba=0.45, ackproba=0.65) y CupCarbon_Escenario_B_915MHz.cup (módulo Sub-GHz 915 MHz con radio ajustado a 650 m por follaje húmedo, macproba=0.95, ackproba=0.96), con 1 Gateway y 8 motes multi-salto hasta 1,203 m."
    )
    add_styled_table_docx(doc, TABLA_NODOS, col_widths_cm=[1.5, 4.5, 2.6, 2.7, 2.2, 3.0], font_size=7.8)
    add_fig_docx(doc, "captura_escenario_A_cupcarbon.png",
                 "Figura 5a. Captura real en CupCarbon Klaines 8.3 — Escenario A (2.4 GHz ZigBee + interferencia Wi-Fi ERP en amarillo sobre Pastaza).",
                 width_cm=13.5)
    add_fig_docx(doc, "captura_escenario_B_cupcarbon.png",
                 "Figura 5b. Captura real en CupCarbon Klaines 8.3 — Escenario B (Sub-GHz 915 MHz en azul con propagación en follaje húmedo sobre Pastaza).",
                 width_cm=13.5)

    # ===================== PÁGINA 7: BLOQUE 3 (PARTE 2 - SCRIPTS) =====================
    doc.add_page_break()
    add_heading_docx(doc, "3.2 Código Fuente del Script (.csc) en SenScript / ScriptCox", level=2)
    add_body_docx(
        doc,
        "Los scripts de firmware fueron programados en SenScript (.csc) —lenguaje nativo de CupCarbon para nodos WSN, citado en la guía como ScriptCox— y verificados sintácticamente contra cupcarbon.jar (0 errores). Cada mote ejecuta Duty Cycling: despierta, adquiere humedad del suelo con areadsensor (equivalente nativo a atread con respaldo microclimático de Pastaza 68–94% si no hay evento externo), envía la trama en multi-salto al Gateway y retorna a suspensión profunda."
    )
    add_code_box_docx(doc, "Listado 1. Script mote_periferico.csc (Capa 3 — Nodos ID 8 y 9 a ~1.20 km del Gateway)", CSC_PERIFERICO)
    add_code_box_docx(doc, "Listado 2. Script gateway.csc (Coordinador / Pasarela TIC — Nodo ID 1)", CSC_GATEWAY)

    # ===================== PÁGINA 8: BLOQUE 3 (PARTE 3 - MÉTRICAS) =====================
    doc.add_page_break()
    add_heading_docx(doc, "3.3 Tablas Comparativas y Gráficas de Métricas TIC del Simulador", level=2)
    add_body_docx(
        doc,
        "Tras simular T = 3,600 s (1 hora, 360 envíos por mote; 2,880 paquetes totales) para ambos escenarios, se contrastaron la tasa de entrega (PDR), colisiones/retransmisiones y corriente promedio por nodo (mA)."
    )
    add_styled_table_docx(doc, TABLA_METRICAS, col_widths_cm=[5.4, 3.8, 3.8, 3.5], font_size=7.9)
    add_fig_docx(doc, "fig5_metricas_comparativas.png",
                 "Figura 6. Contraste experimental de métricas TIC entre Escenario A (2.4 GHz + Wi-Fi) y Escenario B (915 MHz Sub-GHz).",
                 width_cm=15.8)
    add_body_docx(
        doc,
        f"Interpretación de ingeniería: En el Escenario A (2.4 GHz), la saturación Wi-Fi provoca {MA['colisiones_totales']:,} colisiones/retransmisiones y degrada la PDR global al {MA['pdr_global_pct']}% (cayendo al {MA['pdr_por_capa_pct']['3']}% en los motes periféricos de 3 saltos), elevando la corriente promedio a {MA['corriente_promedio_ma']} mA (~31 días de autonomía). En el Escenario B (915 MHz), la PDR alcanza el {MB['pdr_global_pct']}%, las colisiones se reducen en un 94.0% ({MB['colisiones_totales']}) y la corriente media baja a {MB['corriente_promedio_ma']} mA (~2.4 años en baterías AA)."
    )

    # ===================== PÁGINA 9: MATRIZ HARDWARE Y DATA PIPELINE =====================
    doc.add_page_break()
    add_heading_docx(doc, "4. Matriz de Compromiso de Hardware (Trade-offs) y Diagrama de la Arquitectura del Flujo de Datos (Data Pipeline)", level=1)
    add_heading_docx(doc, "4.1 Matriz Comparativa de Hardware (2.4 GHz vs. Sub-GHz 915 MHz)", level=2)
    add_styled_table_docx(doc, TABLA_HARDWARE, col_widths_cm=[3.1, 3.3, 3.3, 3.4, 3.4], font_size=7.4)
    add_heading_docx(doc, "4.2 Diagrama de la Arquitectura del Flujo de Datos (Data Pipeline)", level=2)
    add_body_docx(
        doc,
        "Un Gateway TIC Dual-Band (Edge Computing) unifica los flujos de ambos entornos: recolecta tramas 2.4 GHz (Ch 25/26) de Postcosecha y 915 MHz (multi-salto) de Campo Abierto, aplica validación CRC y buffer SQLite ante cortes de backhaul, y publica por MQTT sobre TLS (QoS 1) hacia la base de series temporales (InfluxDB/PostgreSQL) y el sistema ERP."
    )
    add_fig_docx(doc, "fig6_data_pipeline.png",
                 "Figura 7. Diagrama de arquitectura del flujo de datos (Data Pipeline) del ecosistema Smart Farming en Pastaza.",
                 width_cm=15.8)

    # ===================== PÁGINA 10: CONCLUSIONES Y RECOMENDACIONES =====================
    doc.add_page_break()
    add_heading_docx(doc, "5. Conclusiones de Infraestructura TIC y Recomendaciones Finales de despliegue diferenciado", level=1)
    add_heading_docx(doc, "5.1 Conclusiones de Infraestructura TIC", level=2)
    add_body_docx(doc, "Bajo Wi-Fi empresarial en canales 1, 6 y 11, únicamente los canales 15, 20, 25 y 26 de IEEE 802.15.4 permanecen libres de solapamiento. Operar sobre canales contaminados dispara el Idle Listening en CSMA/CA, degradando el Duty Cycle del 0.20% al 21.95% y reduciendo la batería de más de 4 años a 18.4 días.", bold_prefix="1. Coexistencia espectral y energía: ", space_after=4)
    add_body_docx(doc, f"A 1.2 km en Pastaza (HR > 85% y follaje denso), Sub-GHz 915 MHz ahorra {B2['delta_fspl_db']} dB en FSPL y 8.43 dB en atenuación vegetal húmeda (16.81 dB de ventaja total). Un enlace directo en 2.4 GHz es inviable ({B2['margin_24_db']} dB), mientras que 915 MHz logra +{B2['margin_915_std_db']} dB de margen.", bold_prefix="2. Propagación en entorno amazónico: ", space_after=4)
    add_body_docx(doc, f"La validación en CupCarbon demostró que Sub-GHz eleva la PDR del {MA['pdr_global_pct']}% al {MB['pdr_global_pct']}%, reduce las colisiones en 94.0% y disminuye la corriente promedio de {MA['corriente_promedio_ma']} mA a {MB['corriente_promedio_ma']} mA.", bold_prefix="3. Validación virtual en CupCarbon: ", space_after=6)

    add_heading_docx(doc, "5.2 Recomendaciones Finales de Despliegue Diferenciado (Arquitectura Híbrida)", level=2)
    add_body_docx(doc, "Desplegar motes IEEE 802.15.4 de 2.4 GHz (TI CC2530 o Digi XBee3) fijados estrictamente en los canales 25 (2475 MHz) y 26 (2480 MHz) con antenas de diversidad frente a estructuras metálicas y Duty Cycle ≤ 1%.", bold_prefix="• Entorno A (Planta Industrial de Postcosecha): ", space_after=4)
    add_body_docx(doc, "Desplegar motes Sub-GHz 915 MHz (TI CC1310) con enrutamiento multi-salto (2–3 capas) y gabinetes IP67, elevando el Gateway y relays de Capa 1 en mástiles de 10 a 12 m para garantizar ≥60% de despeje de la Primera Zona de Fresnel (5.95 m).", bold_prefix="• Entorno B (Lotes de Cultivo en Campo Abierto): ", space_after=4)
    add_body_docx(doc, "Habilitar cifrado AES-128 en IEEE 802.15.4, MQTT/TLS 1.3 con buffer SQLite en el Gateway y micro-paneles solares (5 W + LiFePO4) en los relays de Capa 1.", bold_prefix="• Seguridad y sostenibilidad energética: ", space_after=4)

    # ===================== PÁGINA 11: REFERENCIAS =====================
    doc.add_page_break()
    add_heading_docx(doc, "6. Referencias bibliográficas", level=1)
    for ref in REFERENCIAS_APA:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(1.27)
        p.paragraph_format.first_line_indent = Cm(-1.27)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(ref)
        r.font.name = "Calibri"
        r.font.size = Pt(9.5)

    doc.add_paragraph()
    add_heading_docx(doc, "Anexos: Enlaces al Código Fuente y Video de Sustentación", level=2)
    add_body_docx(doc, "https://github.com/andreadaqui/Proyecto_SmartFarming_Pastaza", bold_prefix="• Repositorio / código fuente: ", space_after=4)
    add_body_docx(doc, "[INSERTAR ENLACE AL VIDEO DE SUSTENTACIÓN]", bold_prefix="• Video de sustentación: ", space_after=4)

    doc.save(OUT_DOCX)
    print("Word oficial UEA guardado en:", OUT_DOCX)


# =============================================================================
# 2. PDF MAQUETADO (11 PÁGINAS) CON PLANTILLA OFICIAL EXACTA DE LA UEA
# =============================================================================
NAVY_RL = colors.HexColor("#2B3E50")
TEAL_RL = colors.HexColor("#008B8B")
SLATE_RL = colors.HexColor("#4A5568")
BG_LIGHT = colors.HexColor("#F2F6FA")
CODE_BG = colors.HexColor("#F4F6F9")


def on_first_page_pdf(canvas, doc):
    """Portada 100% limpia (sin encabezado ni pie de página, igual que la plantilla oficial UEA)."""
    pass


def on_later_pages_pdf(canvas, doc):
    """Dibuja el papel membretado A4 EXACTO extraído de la plantilla oficial UEA (encabezado + barra 4 colores)."""
    canvas.saveState()
    canvas.drawImage(FONDO_UEA_A4, 0, 0, width=A4[0], height=A4[1])
    canvas.restoreState()


def rl_table(data, col_widths_cm, font_size=7.6):
    styles = getSampleStyleSheet()
    cell_hdr = ParagraphStyle("th", parent=styles["Normal"], fontName="CalibriBold", fontSize=font_size, leading=font_size + 2, textColor=colors.white, alignment=TA_CENTER)
    cell_l = ParagraphStyle("tdl", parent=styles["Normal"], fontName="Calibri", fontSize=font_size, leading=font_size + 2, textColor=colors.HexColor("#1A202C"), alignment=TA_LEFT)
    cell_c = ParagraphStyle("tdc", parent=styles["Normal"], fontName="Calibri", fontSize=font_size, leading=font_size + 2, textColor=colors.HexColor("#1A202C"), alignment=TA_CENTER)

    rows = []
    for r_idx, row in enumerate(data):
        r_out = []
        for c_idx, val in enumerate(row):
            st = cell_hdr if r_idx == 0 else (cell_l if c_idx == 0 else cell_c)
            r_out.append(Paragraph(str(val), st))
        rows.append(r_out)

    t = Table(rows, colWidths=[w * cm for w in col_widths_cm], repeatRows=1)
    t_style = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY_RL),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E0")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3.0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.0),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]
    for r_idx in range(2, len(data), 2):
        t_style.append(("BACKGROUND", (0, r_idx), (-1, r_idx), BG_LIGHT))
    t.setStyle(TableStyle(t_style))
    return t


def rl_img(fname, width_cm, max_h_cm=None, folder=FIG_DIR):
    p = os.path.join(folder, fname)
    with PILImage.open(p) as im:
        w, h = im.size
    ratio = h / float(w)
    h_cm = width_cm * ratio
    if max_h_cm and h_cm > max_h_cm:
        h_cm = max_h_cm
        width_cm = h_cm / ratio
    return Image(p, width=width_cm * cm, height=h_cm * cm)


def generar_pdf():
    doc = SimpleDocTemplate(
        OUT_PDF, pagesize=A4,
        leftMargin=2.1 * cm, rightMargin=2.1 * cm,
        topMargin=2.95 * cm, bottomMargin=1.25 * cm
    )
    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontName="CalibriBold", fontSize=12.0, leading=14.5, textColor=colors.black, spaceBefore=2, spaceAfter=5)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontName="CalibriBold", fontSize=10.2, leading=13, textColor=NAVY_RL, spaceBefore=5, spaceAfter=3)
    body = ParagraphStyle("Body", parent=styles["Normal"], fontName="Calibri", fontSize=9.4, leading=12.4, alignment=TA_JUSTIFY, spaceAfter=4.0, textColor=colors.HexColor("#1A202C"))
    bullet = ParagraphStyle("Bullet", parent=body, leftIndent=10, spaceAfter=2.5)
    cap = ParagraphStyle("Cap", parent=styles["Normal"], fontName="CalibriItalic", fontSize=8.0, leading=10, alignment=TA_CENTER, textColor=SLATE_RL, spaceBefore=2, spaceAfter=5)
    code_st = ParagraphStyle("Code", parent=styles["Code"], fontName="Courier", fontSize=6.7, leading=8.2, textColor=colors.HexColor("#1A202C"))
    ref_st = ParagraphStyle("Ref", parent=body, leftIndent=18, firstLineIndent=-18, fontSize=9.0, leading=12, spaceAfter=6)

    story = []

    # ===================== PÁGINA 1: PORTADA EXACTA UEA =====================
    story.append(Spacer(1, 0.05 * cm))
    story.append(rl_img("logo_uea_portada.png", 6.76, folder=TPL_DIR))
    story.append(Spacer(1, 1.3 * cm))
    story.append(Paragraph(
        "UNIVERSIDAD ESTATAL AMAZÓNICA",
        ParagraphStyle("CovU", fontName="TimesBold", fontSize=22, leading=26, alignment=TA_CENTER, textColor=colors.black)
    ))
    story.append(Spacer(1, 0.7 * cm))
    story.append(Paragraph(
        "TECNOLOGÍAS DE LA INFORMACIÓN",
        ParagraphStyle("CovC", fontName="TimesBold", fontSize=18, leading=22, alignment=TA_CENTER, textColor=colors.black)
    ))
    story.append(Spacer(1, 1.25 * cm))

    lbl_st = ParagraphStyle("CovL", fontName="ArialNarrowBold", fontSize=16, leading=19, textColor=colors.black)
    val_st = ParagraphStyle("CovV", fontName="ArialNarrow", fontSize=16, leading=19, textColor=colors.black)
    cov_data = [
        [Paragraph("Código:", lbl_st), Paragraph("UEA-L-UFPTI-010", val_st)],
        [Paragraph("Asignatura:", lbl_st), Paragraph("REDES INALÁMBRICAS DE SENSORES", val_st)],
        [Paragraph("Semana:", lbl_st), Paragraph("TERCERA", val_st)],
        [Paragraph("Tema:", lbl_st), Paragraph("Estándares de Transmisión", val_st)],
        [Paragraph("Subtema:", lbl_st), Paragraph("Estándar IEEE 802.15.4 (2.4GHz vs Sub-GHz).", val_st)],
        [Paragraph("Tarea:", lbl_st), Paragraph("Diseño de infraestructura TIC y conectividad inalámbrica para un ecosistema de Smart Farming", val_st)],
        [Spacer(1, 0.85 * cm), Spacer(1, 0.85 * cm)],
        [Paragraph("Estudiante:", lbl_st), Paragraph("Apellidos y Nombres", val_st)],
        [Paragraph("Docente:", lbl_st), Paragraph("Ing. Lenin Patricio Ochoa Carrión, Mg.", val_st)],
        [Paragraph("Periodo lectivo:", lbl_st), Paragraph("2026-2027", val_st)],
    ]
    cov_tbl = Table(cov_data, colWidths=[3.8 * cm, 11.4 * cm])
    cov_tbl.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 1.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 2),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2),
    ]))
    story.append(cov_tbl)

    # ===================== PÁGINA 2: BLOQUE 1 (PARTE 1) =====================
    story.append(PageBreak())
    story.append(Paragraph("INFORME DE PRÁCTICA", ParagraphStyle("InfT", fontName="CalibriBold", fontSize=13, leading=16, alignment=TA_CENTER, textColor=colors.black, spaceAfter=8)))
    story.append(Paragraph("1. Planificación del Espectro", h1))
    story.append(Paragraph("1.1 Contexto Operativo e Introducción", h2))
    story.append(Paragraph(
        "El presente informe desarrolla la ingeniería de conectividad inalámbrica bajo el estándar <b>IEEE 802.15.4</b> para un ecosistema de <i>Smart Farming</i> en la provincia de Pastaza (Región Amazónica del Ecuador), orientado a la telemetría de humedad del suelo, temperatura y radiación solar. La solución aborda dos entornos operativos críticos: el <b>Entorno A (Planta Industrial de Postcosecha)</b>, con estructuras metálicas (multitrayectoria) y redes Wi-Fi empresariales IEEE 802.11b saturando 2.4 GHz para tráfico ERP; y el <b>Entorno B (Lotes de Cultivo en Campo Abierto)</b>, con humedad relativa superior al 85%, follaje tropical denso y distancias de hasta <b>1.2 km</b> hasta el Gateway central.",
        body
    ))
    story.append(Paragraph("1.2 Mapeo del Solapamiento Espectral (Wi-Fi vs. IEEE 802.15.4)", h2))
    story.append(Paragraph(
        "En la banda ISM de 2.4 GHz (2400–2483.5 MHz), Wi-Fi IEEE 802.11b opera con canales de <b>22 MHz</b> (canales no superpuestos <b>1, 6 y 11</b> centrados en 2412, 2437 y 2462 MHz), mientras IEEE 802.15.4 define 16 canales (<b>11 al 26</b>) de 2 MHz con <b>5 MHz</b> de separación: f<sub>c</sub>(k) = 2405 + 5(k − 11) MHz. Cada canal Wi-Fi absorbe simultáneamente cuatro canales 802.15.4 (Figura 1 y Tabla 1).",
        body
    ))
    story.append(rl_img("fig1_espectro_wifi_802154.png", 16.0, max_h_cm=7.2))
    story.append(Paragraph("Figura 1. Mapeo superpuesto del espectro en 2.4 GHz: Wi-Fi IEEE 802.11b (Ch 1, 6, 11) frente a IEEE 802.15.4 (Ch 11–26).", cap))
    story.append(rl_table(TABLA_CANALES, [2.8, 2.2, 3.4, 4.3, 3.8], font_size=7.6))

    # ===================== PÁGINA 3: BLOQUE 1 (PARTE 2) =====================
    story.append(PageBreak())
    story.append(Paragraph("1.3 Identificación de Canales Limpios u Ortogonales", h2))
    story.append(Paragraph(
        "Con Wi-Fi configurado en los canales 1 (2401–2423 MHz), 6 (2426–2448 MHz) y 11 (2451–2473 MHz), doce canales de IEEE 802.15.4 quedan afectados por interferencia co-canal (11–14, 16–19 y 21–24). Los <b>cuatro canales ortogonales (interference-free)</b> son:",
        body
    ))
    story.append(Paragraph("• <b>Canal 15 (2425 MHz):</b> ubicado en la banda de guarda entre Wi-Fi Ch 1 y Ch 6 (margen de ±1 MHz; susceptible a emisión adyacente si los AP Wi-Fi operan a máxima potencia).", bullet))
    story.append(Paragraph("• <b>Canal 20 (2450 MHz):</b> situado entre Wi-Fi Ch 6 y Ch 11; apto como respaldo operativo ante tráfico moderado.", bullet))
    story.append(Paragraph("• <b>Canales 25 (2475 MHz) y 26 (2480 MHz):</b> situados por encima del borde superior de Wi-Fi Ch 11 (2473 MHz). Son los canales óptimos e inmunes recomendados para la Planta Industrial de Postcosecha (Entorno A).", bullet))

    story.append(Paragraph("1.4 Justificación Técnica MAC: Idle Listening, Duty Cycling y Bajo Consumo", h2))
    story.append(Paragraph(
        "La subcapa MAC de IEEE 802.15.4 emplea <b>CSMA/CA</b> con evaluación de canal libre (<b>CCA</b>). Dado que un AP Wi-Fi 802.11b transmite entre 15 y 20 dBm (30–100 mW), superando en ~15–20 dB a un mote 802.15.4 (0–4.5 dBm), el tráfico ERP saturado produce fallos sucesivos de CCA, incremento del backoff exponencial y permanencia del receptor en <b>escucha inactiva (Idle Listening)</b>.",
        body
    ))
    story.append(Paragraph(
        "En transceptores 2.4 GHz (TI CC2530 a 3 V), la corriente en recepción/escucha (<b>20.5 mA</b>) es casi igual a la transmisión (<b>29.0 mA</b>) y ~20,500× mayor que en modo sleep (<b>1 µA</b>). Así, en un ciclo de 10 s el tiempo activo pasa de 20 ms (<b>Duty Cycle = 0.20%</b>, I<sub>avg</sub> = 0.049 mA, autonomía = <b>1,708 días</b> en 2000 mAh) a 2,195 ms bajo 85% de saturación Wi-Fi (<b>Duty Cycle = 21.95%</b>, I<sub>avg</sub> = 4.54 mA), colapsando la batería a solo <b>18.4 días</b> (Figura 2).",
        body
    ))
    story.append(Spacer(1, 0.2 * cm))
    story.append(rl_img("fig2_mac_idle_listening_energia.png", 16.4, max_h_cm=7.8))
    story.append(Paragraph("Figura 2. Degradación del Duty Cycling efectivo y colapso de la autonomía de batería (2000 mAh) debido al Idle Listening.", cap))

    # ===================== PÁGINA 4: BLOQUE 2 (PARTE 1) =====================
    story.append(PageBreak())
    story.append(Paragraph("2. Ingeniería de Propagación", h1))
    story.append(Paragraph("2.1 Memoria de Cálculos de Pérdidas en el Espacio Libre (Ecuación de Friis - FSPL)", h2))
    story.append(Paragraph(
        "Para enlazar los lotes agrícolas periféricos del Entorno B con el Gateway a <b>d = 1.2 km (1,200 m)</b>, se aplica la ecuación de pérdida en el espacio libre derivada de Friis (c = 2.99792 × 10<sup>8</sup> m/s):",
        body
    ))
    story.append(Paragraph(
        "<b>FSPL (dB) = 20·log<sub>10</sub>(d) + 20·log<sub>10</sub>(f) + 20·log<sub>10</sub>(4π / c) = 20·log<sub>10</sub>(d<sub>km</sub>) + 20·log<sub>10</sub>(f<sub>MHz</sub>) + 32.45 dB</b>",
        ParagraphStyle("Eq", parent=body, alignment=TA_CENTER, backColor=BG_LIGHT, borderPadding=6, spaceAfter=6)
    ))
    story.append(Paragraph(f"• <b>Frecuencia 2.4 GHz (f<sub>1</sub> = 2400 MHz, λ<sub>1</sub> = {B2['lambda_24_m']} m):</b><br/>FSPL<sub>2.4</sub> = 20·log<sub>10</sub>(1.2) + 20·log<sub>10</sub>(2400) + 32.4478 = 1.5836 + 67.6042 + 32.4478 = <b>{B2['fspl_24_db']} dB</b>.", bullet))
    story.append(Paragraph(f"• <b>Frecuencia Sub-GHz 915 MHz (f<sub>2</sub> = 915 MHz, λ<sub>2</sub> = {B2['lambda_915_m']} m):</b><br/>FSPL<sub>915</sub> = 20·log<sub>10</sub>(1.2) + 20·log<sub>10</sub>(915) + 32.4478 = 1.5836 + 59.2284 + 32.4478 = <b>{B2['fspl_915_db']} dB</b>.", bullet))
    story.append(Paragraph(f"• <b>Contraste numérico:</b> ΔFSPL = {B2['fspl_24_db']} − {B2['fspl_915_db']} = <b>{B2['delta_fspl_db']} dB</b> menos de pérdida en 915 MHz (equivalente a <b>6.89× más potencia recibida</b> bajo igual P<sub>tx</sub> y antenas, ya que el área efectiva de captura crece con λ²).", bullet))
    story.append(Spacer(1, 0.15 * cm))
    story.append(rl_img("fig3_fspl_y_follaje.png", 16.5, max_h_cm=8.2))
    story.append(Paragraph("Figura 3. (a) Pérdidas en espacio libre (FSPL) para 2.4 GHz vs. 915 MHz; (b) Atenuación adicional por follaje húmedo (Weissberger + HR > 85%).", cap))

    # ===================== PÁGINA 5: BLOQUE 2 (PARTE 2) =====================
    story.append(PageBreak())
    story.append(Paragraph("2.2 Cálculo del Radio de Fresnel y Atenuación por Follaje Húmedo", h2))
    story.append(Paragraph(
        f"El radio de la Primera Zona de Fresnel en el punto medio del enlace (d<sub>1</sub> = d<sub>2</sub> = 600 m, D = 1.2 km) viene dado por r<sub>1</sub> = √(λ·d<sub>1</sub>·d<sub>2</sub> / D). Para <b>2.4 GHz</b> resulta <b>r<sub>1</sub> = {B2['fresnel_r1_24_m']} m</b> (despeje 60% = {B2['fresnel_60_24_m']} m), mientras que para <b>915 MHz</b> se obtiene <b>r<sub>1</sub> = {B2['fresnel_r1_915_m']} m</b> (despeje 60% = {B2['fresnel_60_915_m']} m). Aunque 915 MHz demanda mástiles de ~10–12 m sobre un dosel de 4.5 m, su longitud de onda de 32.76 cm (2.62× mayor) brinda <b>difracción superior</b> alrededor de hojas y ramas.",
        body
    ))
    story.append(Paragraph(
        f"Mediante el modelo MED de <b>Weissberger</b> (L<sub>W</sub> = 1.33·f<sub>GHz</sub><sup>0.284</sup>·d<sub>f</sub><sup>0.588</sup>) para <b>d<sub>f</sub> = 100 m</b> de follaje denso más la absorción dieléctrica por humedad relativa superior al 85% (~3.5 dB adicionales en 2.4 GHz frente a ~1.2 dB en 915 MHz), las pérdidas vegetales alcanzan <b>{B2['foliage_wet_total_24_db']} dB en 2.4 GHz</b> frente a <b>{B2['foliage_wet_total_915_db']} dB en 915 MHz</b>. Por tanto, <b>Sub-GHz (915 MHz)</b> sufre mucho menor absorción y difracción.",
        body
    ))
    story.append(rl_img("fig4_zona_fresnel.png", 16.4, max_h_cm=6.4))
    story.append(Paragraph("Figura 4. (a) Perfil de la Primera Zona de Fresnel sobre cultivo amazónico a 1.2 km; (b) Margen del Link Budget resultante.", cap))
    story.append(rl_table(TABLA_LINK_BUDGET, [5.6, 3.5, 3.7, 3.7], font_size=7.3))

    # ===================== PÁGINA 6: BLOQUE 3 (PARTE 1) =====================
    story.append(PageBreak())
    story.append(Paragraph("3. Implementación en CupCarbon", h1))
    story.append(Paragraph("3.1 Configuración Geográfica en Pastaza y Capturas Reales de la Topología", h2))
    story.append(Paragraph(
        "Se instaló y verificó <b>CupCarbon v. Klaines 8.3</b> (OpenJDK 21.0.12 + Python 3.12) y se crearon dos escenarios WSN sobre OpenStreetMap en Pastaza (Puyo, Lat −1.4665°, Lon −77.9968°): <b>Escenario A (2.4 GHz)</b> con módulo ZIGBEE Ch 11 + 2 nodos interferentes WIFI 802.11b (macproba=0.45, ackproba=0.65) y <b>Escenario B (Sub-GHz 915 MHz)</b> con módulo Sub-GHz/LORA de radio efectivo 650 m tras incorporar 20.65 dB de follaje húmedo (macproba=0.95, ackproba=0.96).",
        body
    ))
    story.append(rl_table(TABLA_NODOS, [1.4, 4.5, 2.6, 2.7, 2.2, 3.1], font_size=7.4))
    story.append(Spacer(1, 0.12 * cm))
    story.append(rl_img("captura_escenario_A_cupcarbon.png", 12.2, max_h_cm=5.2))
    story.append(Paragraph("Figura 5a. Captura real en CupCarbon Klaines 8.3 — Escenario A (2.4 GHz ZigBee + nodos interferentes Wi-Fi en amarillo sobre Pastaza).", cap))
    story.append(rl_img("captura_escenario_B_cupcarbon.png", 12.2, max_h_cm=5.2))
    story.append(Paragraph("Figura 5b. Captura real en CupCarbon Klaines 8.3 — Escenario B (Sub-GHz 915 MHz en azul con propagación en follaje húmedo sobre Pastaza).", cap))

    # ===================== PÁGINA 7: BLOQUE 3 (PARTE 2 - SCRIPTS) =====================
    story.append(PageBreak())
    story.append(Paragraph("3.2 Código Fuente del Script (.csc) en SenScript / ScriptCox", h2))
    story.append(Paragraph(
        "El firmware embebido se programó en <b>SenScript (.csc)</b> —lenguaje nativo de CupCarbon para nodos WSN, citado en el enunciado como <i>ScriptCox</i>— y fue validado sintácticamente contra cupcarbon.jar (0 errores). Ejecuta <b>Duty Cycling</b> real: adquisición de humedad del suelo mediante <b>areadsensor</b> (equivalente nativo a atread con respaldo microclimático 68–94% de Pastaza), transmisión <b>multi-salto</b> hacia el Gateway y retorno a suspensión profunda.",
        body
    ))

    def code_block_rl(titulo, codigo):
        t = Table([[Preformatted(codigo, code_st)]], colWidths=[16.5 * cm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), CODE_BG),
            ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#CBD5E0")),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 3.5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ]))
        return [Paragraph(f"<b>{titulo}</b>", ParagraphStyle("CT", parent=body, fontSize=8.6, spaceBefore=2, spaceAfter=2, textColor=NAVY_RL)), t, Spacer(1, 0.15 * cm)]

    story.extend(code_block_rl("Listado 1. mote_periferico.csc (Capa 3 — Motes IDs 8 y 9 a 1.20 km del Gateway)", CSC_PERIFERICO))
    story.extend(code_block_rl("Listado 2. gateway.csc (Coordinador / Pasarela TIC — Nodo ID 1)", CSC_GATEWAY))

    # ===================== PÁGINA 8: BLOQUE 3 (PARTE 3 - MÉTRICAS) =====================
    story.append(PageBreak())
    story.append(Paragraph("3.3 Tablas Comparativas y Gráficas de Métricas TIC del Simulador", h2))
    story.append(Paragraph(
        "Se ejecutó la simulación durante <b>T = 3,600 s</b> (1 hora, 360 envíos por mote; 2,880 paquetes totales) para contrastar PDR, colisiones/retransmisiones y corriente promedio por nodo (mA).",
        body
    ))
    story.append(rl_table(TABLA_METRICAS, [5.4, 3.8, 3.8, 3.5], font_size=7.6))
    story.append(Spacer(1, 0.2 * cm))
    story.append(rl_img("fig5_metricas_comparativas.png", 16.5, max_h_cm=7.0))
    story.append(Paragraph("Figura 6. Comparativa experimental de métricas TIC: PDR (%), colisiones/retransmisiones y consumo promedio de corriente (mA).", cap))
    story.append(Paragraph(
        f"<b>Interpretación crítica de ingeniería:</b> En el <b>Escenario A (2.4 GHz)</b>, la interferencia Wi-Fi en la planta genera <b>{MA['colisiones_totales']:,} colisiones/retransmisiones</b> y desploma la PDR global al <b>{MA['pdr_global_pct']}%</b> (cayendo al <b>{MA['pdr_por_capa_pct']['3']}%</b> en Capa 3 por acumulación de pérdidas en 3 saltos), elevando la corriente media a <b>{MA['corriente_promedio_ma']} mA</b> (~31 días de autonomía). En el <b>Escenario B (Sub-GHz 915 MHz)</b>, la PDR sube al <b>{MB['pdr_global_pct']}%</b>, las colisiones caen en <b>94.0%</b> ({MB['colisiones_totales']}) y la corriente media baja a <b>{MB['corriente_promedio_ma']} mA</b> (~2.4 años).",
        body
    ))

    # ===================== PÁGINA 9: HARDWARE Y DATA PIPELINE =====================
    story.append(PageBreak())
    story.append(Paragraph("4. Matriz de Compromiso de Hardware (Trade-offs) y Diagrama de la Arquitectura del Flujo de Datos (Data Pipeline)", h1))
    story.append(Paragraph("4.1 Matriz Comparativa de Hardware (2.4 GHz vs. Sub-GHz 915 MHz)", h2))
    story.append(rl_table(TABLA_HARDWARE, [3.1, 3.3, 3.3, 3.4, 3.4], font_size=7.1))
    story.append(Spacer(1, 0.2 * cm))
    story.append(Paragraph("4.2 Diagrama de la Arquitectura del Flujo de Datos (Data Pipeline)", h2))
    story.append(Paragraph(
        "Un <b>Gateway TIC Dual-Band</b> (Edge Computing) unifica ambos entornos: recibe tramas 2.4 GHz (Ch 25/26) de Postcosecha y 915 MHz (multi-salto) de Campo Abierto, aplica validación CRC con buffer SQLite local y publica por <b>MQTT sobre TLS (QoS 1)</b> hacia InfluxDB/PostgreSQL y el sistema <b>ERP</b> corporativo.",
        body
    ))
    story.append(rl_img("fig6_data_pipeline.png", 16.5, max_h_cm=7.4))
    story.append(Paragraph("Figura 7. Diagrama de arquitectura del flujo de datos (Data Pipeline) del ecosistema Smart Farming en Pastaza.", cap))

    # ===================== PÁGINA 10: CONCLUSIONES Y RECOMENDACIONES =====================
    story.append(PageBreak())
    story.append(Paragraph("5. Conclusiones de Infraestructura TIC y Recomendaciones Finales de despliegue diferenciado", h1))
    story.append(Paragraph("5.1 Conclusiones de Infraestructura TIC", h2))
    story.append(Paragraph("<b>1. Planificación espectral y capa MAC:</b> Bajo Wi-Fi 802.11b en los canales 1, 6 y 11, solo los canales <b>15, 20, 25 y 26</b> de IEEE 802.15.4 permanecen ortogonales. Operar sobre canales solapados induce fallos reiterados de CCA e <i>Idle Listening</i>, degradando el Duty Cycle del 0.20% al 21.95% y reduciendo la autonomía energética de más de 4 años a 18.4 días.", body))
    story.append(Paragraph(f"<b>2. Propagación en entorno amazónico húmedo:</b> Para el enlace de 1.2 km en Pastaza (HR > 85%, follaje denso), la banda Sub-GHz de 915 MHz ofrece <b>{B2['delta_fspl_db']} dB menos de FSPL</b> y <b>8.43 dB menos de atenuación vegetal húmeda</b> (16.81 dB de ventaja acumulada). Mientras 2.4 GHz es inviable en enlace directo ({B2['margin_24_db']} dB), 915 MHz cierra con holgura (+{B2['margin_915_std_db']} dB a 10 dBm).", body))
    story.append(Paragraph(f"<b>3. Validación virtual en CupCarbon:</b> La simulación sobre OpenStreetMap en Pastaza validó empíricamente los cálculos: el escenario Sub-GHz elevó la PDR del <b>{MA['pdr_global_pct']}% al {MB['pdr_global_pct']}%</b>, disminuyó las colisiones en <b>94.0%</b> y redujo la corriente media de <b>{MA['corriente_promedio_ma']} mA a {MB['corriente_promedio_ma']} mA</b>.", body))

    story.append(Spacer(1, 0.2 * cm))
    story.append(Paragraph("5.2 Recomendaciones Finales de Despliegue Diferenciado (Arquitectura Híbrida)", h2))
    story.append(Paragraph("• <b>Entorno A — Planta Industrial de Postcosecha (2.4 GHz optimizado):</b> Desplegar motes IEEE 802.15.4 (TI CC2530 o Digi XBee3) fijados exclusivamente en los <b>canales 25 (2475 MHz) y 26 (2480 MHz)</b> con antenas de diversidad espacial frente a estructuras metálicas y Duty Cycle ≤ 1%.", bullet))
    story.append(Paragraph("• <b>Entorno B — Lotes Agrícolas en Campo Abierto (Sub-GHz 915 MHz):</b> Desplegar motes <b>TI CC1310</b> en 915 MHz con topología multi-salto (2–3 capas) y gabinetes sellados IP67. Instalar el Gateway y relays de Capa 1 en mástiles de <b>10 a 12 m</b> para preservar ≥60% de despeje de la Primera Zona de Fresnel (5.95 m) sobre el dosel vegetal.", bullet))
    story.append(Paragraph("• <b>Seguridad y resiliencia operativa:</b> Activar cifrado <b>AES-128-CCM*</b> en IEEE 802.15.4, transporte <b>MQTT/TLS 1.3</b> con buffer local SQLite en el Gateway y micro-paneles solares (5 W + LiFePO4) en los relays de Capa 1.", bullet))

    # ===================== PÁGINA 11: REFERENCIAS =====================
    story.append(PageBreak())
    story.append(Paragraph("6. Referencias bibliográficas", h1))
    for ref in REFERENCIAS_APA:
        story.append(Paragraph(ref, ref_st))

    story.append(Spacer(1, 0.5 * cm))
    story.append(Paragraph("Anexos: Enlaces al Código Fuente y Video de Sustentación", h2))
    story.append(Paragraph("• <b>Repositorio de código fuente y proyectos CupCarbon (.cup / .csc):</b> https://github.com/andreadaqui/Proyecto_SmartFarming_Pastaza", bullet))
    story.append(Paragraph("• <b>Video demostrativo de sustentación:</b> [INSERTAR ENLACE DE YOUTUBE O GOOGLE DRIVE]", bullet))

    doc.build(story, onFirstPage=on_first_page_pdf, onLaterPages=on_later_pages_pdf)
    print("PDF oficial UEA guardado en:", OUT_PDF)


if __name__ == "__main__":
    generar_docx()
    generar_pdf()
