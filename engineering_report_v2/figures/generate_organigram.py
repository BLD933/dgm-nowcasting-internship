#!/usr/bin/env python3
"""
Generate the Official DGM Organigram in English for the Academic Internship Report.
Faithfully mirrors the official structure published by MarocMétéo (Decree No. 2.19.1094).
High-level, uncluttered, highly legible vector rendering on an A4 portrait canvas (zero text overlap, zero overflow).
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch

def draw_official_dgm_organigram(output_path):
    # Canvas dimensions: 15.0 x 21.0 inches at 300 dpi (4500 x 6300 px)
    # Coordinate system: X: 0 to 1500, Y: 0 to 2100
    fig, ax = plt.subplots(figsize=(15.0, 21.0), dpi=300)
    ax.set_xlim(0, 1500)
    ax.set_ylim(0, 2100)
    ax.axis('off')

    # Brand Colors (EHTP & Moroccan Meteorological Service Identity)
    c_ehtp_terra  = '#843116'  # Terracotta
    c_ehtp_ochre  = '#e69544'  # Warm Ochre
    c_ehtp_slate  = '#487db3'  # Slate Blue
    c_navy_dark   = '#0f172a'  # Dark Slate
    c_navy_brand  = '#1e3a8a'  # DGM Deep Blue
    c_text_main   = '#0f172a'
    c_text_sub    = '#475569'

    # Background canvas
    ax.add_patch(patches.Rectangle((0, 0), 1500, 2100, facecolor='#ffffff', edgecolor='none'))

    # Outer Academic Frame
    ax.add_patch(FancyBboxPatch((18, 18), 1464, 2064, boxstyle="round,pad=0,rounding_size=10",
                                facecolor='none', edgecolor='#cbd5e1', linewidth=1.5))
    ax.add_patch(FancyBboxPatch((26, 26), 1448, 2048, boxstyle="round,pad=0,rounding_size=8",
                                facecolor='none', edgecolor='#e2e8f0', linewidth=0.8))

    # =========================================================================
    # LEVEL 0: SUPERVISORY AUTHORITY (Y: 2005 - 2065)
    # =========================================================================
    ax.add_patch(FancyBboxPatch((350, 2005), 800, 60, boxstyle="round,pad=0,rounding_size=6",
                                facecolor=c_navy_dark, edgecolor='#000000', linewidth=1.2))
    ax.text(750, 2042, "KINGDOM OF MOROCCO", ha='center', va='center',
            fontsize=11.5, fontweight='bold', color='#94a3b8')
    ax.text(750, 2022, "MINISTRY OF EQUIPMENT AND WATER", ha='center', va='center',
            fontsize=14.5, fontweight='bold', color='#ffffff')

    # Arrow Down to DG
    ax.annotate('', xy=(750, 1955), xytext=(750, 2005),
                arrowprops=dict(arrowstyle="-|>", color='#475569', lw=2.0, mutation_scale=12))

    # =========================================================================
    # LEVEL 1: GENERAL DIRECTORATE (Y: 1845 - 1955)
    # =========================================================================
    # Director General Box
    dg_w, dg_h = 600, 85
    dg_x, dg_y = 450, 1870
    ax.add_patch(FancyBboxPatch((dg_x, dg_y), dg_w, dg_h, boxstyle="round,pad=0,rounding_size=8",
                                facecolor='#ffffff', edgecolor=c_navy_brand, linewidth=2.5))
    ax.add_patch(FancyBboxPatch((dg_x, dg_y + dg_h - 14), dg_w, 14, boxstyle="round,pad=0,rounding_size=4",
                                facecolor=c_navy_brand, edgecolor=c_navy_brand))
    ax.text(750, dg_y + 47, "DIRECTOR GENERAL", ha='center', va='center',
            fontsize=17.0, fontweight='bold', color=c_navy_dark)
    ax.text(750, dg_y + 22, "Direction Générale de la Météorologie (DGM / MarocMétéo)", ha='center', va='center',
            fontsize=11.5, fontstyle='italic', color=c_text_sub)

    # Attached Staff Units (Left & Right of DG)
    # Left: Financial & Administrative Affairs
    aff_w, aff_h = 350, 125
    aff_x, aff_y = 50, 1850
    ax.add_patch(FancyBboxPatch((aff_x, aff_y), aff_w, aff_h, boxstyle="round,pad=0,rounding_size=6",
                                facecolor='#ffffff', edgecolor='#64748b', linewidth=1.4))
    ax.add_patch(FancyBboxPatch((aff_x, aff_y + aff_h - 28), aff_w, 28, boxstyle="round,pad=0,rounding_size=4",
                                facecolor='#f1f5f9', edgecolor='#cbd5e1', linewidth=1.0))
    ax.text(aff_x + aff_w/2, aff_y + aff_h - 14, "Financial & Administrative Affairs", ha='center', va='center',
            fontsize=11.5, fontweight='bold', color=c_navy_dark)
    ax.text(aff_x + 18, aff_y + 75, "• S/ Programming & Financing", fontsize=10.2, color=c_text_main)
    ax.text(aff_x + 18, aff_y + 53, "• S/ Procurement & Accounting", fontsize=10.2, color=c_text_main)
    ax.text(aff_x + 18, aff_y + 31, "• S/ Human Resources & Staff", fontsize=10.2, color=c_text_main)
    ax.text(aff_x + 18, aff_y + 9,  "• S/ General Services & Logistics", fontsize=10.2, color=c_text_main)

    # Right: Audit & Management Control
    aud_w, aud_h = 350, 85
    aud_x, aud_y = 1100, 1870
    ax.add_patch(FancyBboxPatch((aud_x, aud_y), aud_w, aud_h, boxstyle="round,pad=0,rounding_size=6",
                                facecolor='#ffffff', edgecolor='#64748b', linewidth=1.4))
    ax.add_patch(FancyBboxPatch((aud_x, aud_y + aud_h - 28), aud_w, 28, boxstyle="round,pad=0,rounding_size=4",
                                facecolor='#f1f5f9', edgecolor='#cbd5e1', linewidth=1.0))
    ax.text(aud_x + aud_w/2, aud_y + aud_h - 14, "Audit & Management Control", ha='center', va='center',
            fontsize=11.5, fontweight='bold', color=c_navy_dark)
    ax.text(aud_x + 18, aud_y + 36, "• S/ Internal Audit & Inspection", fontsize=10.2, color=c_text_main)
    ax.text(aud_x + 18, aud_y + 14, "• S/ Management Control & Governance", fontsize=10.2, color=c_text_main)

    # Horizontal connector from DG to side staff units
    ax.plot([400, dg_x], [1912, 1912], color='#64748b', lw=1.8, linestyle='--')
    ax.plot([dg_x + dg_w, aud_x], [1912, 1912], color='#64748b', lw=1.8, linestyle='--')

    # Tricolor Decorative Band
    band_y = 1820
    ax.add_patch(FancyBboxPatch((50, band_y), 540, 6, boxstyle="round,pad=0,rounding_size=2",
                                facecolor=c_ehtp_terra, edgecolor='none'))
    ax.add_patch(FancyBboxPatch((600, band_y), 420, 6, boxstyle="round,pad=0,rounding_size=2",
                                facecolor=c_ehtp_ochre, edgecolor='none'))
    ax.add_patch(FancyBboxPatch((1030, band_y), 420, 6, boxstyle="round,pad=0,rounding_size=2",
                                facecolor=c_ehtp_slate, edgecolor='none'))

    # Connector tree from DG down to the two Central Directorates
    ax.plot([750, 750], [1870, 1780], color='#475569', lw=2.2)
    ax.plot([390, 1110], [1780, 1780], color='#475569', lw=2.2)
    ax.annotate('', xy=(390, 1750), xytext=(390, 1780),
                arrowprops=dict(arrowstyle="-|>", color='#475569', lw=2.2, mutation_scale=12))
    ax.annotate('', xy=(1110, 1750), xytext=(1110, 1780),
                arrowprops=dict(arrowstyle="-|>", color='#475569', lw=2.2, mutation_scale=12))

    # =========================================================================
    # LEVEL 2: THE TWO CENTRAL TECHNICAL DIRECTORATES (Y: 820 - 1750)
    # =========================================================================

    col_w = 680
    left_x = 50
    right_x = 770

    # -------------------------------------------------------------------------
    # LEFT PILLAR: DPRM (DIRECTORATE OF FORECASTING & RESEARCH)
    # -------------------------------------------------------------------------
    dprm_hdr = FancyBboxPatch((left_x, 1690), col_w, 60, boxstyle="round,pad=0,rounding_size=6",
                              facecolor=c_navy_brand, edgecolor=c_navy_brand)
    ax.add_patch(dprm_hdr)
    ax.text(left_x + col_w/2, 1730, "DIRECTORATE OF METEOROLOGICAL FORECASTING", ha='center', va='center',
            fontsize=13.0, fontweight='bold', color='#ffffff')
    ax.text(left_x + col_w/2, 1707, "& RESEARCH (DPRM)", ha='center', va='center',
            fontsize=13.0, fontweight='bold', color='#93c5fd')

    # DPRM Box 1: National Forecasting Center (CNP) (Y: 1475 to 1670)
    cnp_y = 1475
    cnp_h = 195
    ax.add_patch(FancyBboxPatch((left_x, cnp_y), col_w, cnp_h, boxstyle="round,pad=0,rounding_size=6",
                                facecolor='#ffffff', edgecolor='#93c5fd', linewidth=1.5))
    ax.add_patch(FancyBboxPatch((left_x, cnp_y + cnp_h - 34), col_w, 34, boxstyle="round,pad=0,rounding_size=4",
                                facecolor='#eff6ff', edgecolor='#bfdbfe', linewidth=1.0))
    ax.text(left_x + 18, cnp_y + cnp_h - 17, "National Forecasting Center (CNP)", fontsize=12.0, fontweight='bold', color=c_navy_brand)
    
    ax.text(left_x + 20, cnp_y + 130, "• S/ General Weather Forecasting (24/7 National Vigilance & Warnings)", fontsize=10.5, color=c_text_main)
    ax.text(left_x + 20, cnp_y + 102, "• S/ Marine Meteorology (Offshore & Coastal Forecasts, Wave Tracking)", fontsize=10.5, color=c_text_main)
    ax.text(left_x + 20, cnp_y + 74,  "• S/ Aeronautical Meteorology (Civil Aviation Safety & FIR Casablanca)", fontsize=10.5, color=c_text_main)
    ax.text(left_x + 20, cnp_y + 46,  "• S/ Forecast Verification & Quality of Service Monitoring", fontsize=10.5, color=c_text_main)
    ax.text(left_x + 20, cnp_y + 18,  "• S/ Operational Coordination & Forecaster Displays (SYNERGIE)", fontsize=10.5, color=c_text_main)

    # DPRM Box 2: National Center for Meteorological Research (CNRM) [HOST RESEARCH CENTER] (Y: 1105 to 1455)
    cnrm_y = 1105
    cnrm_h = 350
    ax.add_patch(FancyBboxPatch((left_x, cnrm_y), col_w, cnrm_h, boxstyle="round,pad=0,rounding_size=6",
                                facecolor='#fffdfa', edgecolor=c_ehtp_terra, linewidth=2.5))
    ax.add_patch(FancyBboxPatch((left_x, cnrm_y + cnrm_h - 36), col_w, 36, boxstyle="round,pad=0,rounding_size=4",
                                facecolor=c_ehtp_terra, edgecolor=c_ehtp_terra))
    ax.text(left_x + 18, cnrm_y + cnrm_h - 18, "National Center for Meteorological Research (CNRM)", fontsize=12.2, fontweight='bold', color='#ffffff')

    # Dedicated Internship Callout Badge inside CNRM
    badge_w = col_w - 36
    badge_h = 105
    badge_x = left_x + 18
    badge_y = cnrm_y + 195
    ax.add_patch(FancyBboxPatch((badge_x, badge_y), badge_w, badge_h, boxstyle="round,pad=0,rounding_size=6",
                                facecolor='#fef3c7', edgecolor=c_ehtp_ochre, linewidth=1.8))
    
    ax.text(badge_x + 16, badge_y + 82, "★ HOST ENGINEERING INTERNSHIP RESEARCH UNIT (EHTP - SIP) ★",
            fontsize=10.5, fontweight='bold', color=c_ehtp_terra)
    ax.text(badge_x + 16, badge_y + 60, "Applied Models & Remote Sensing Unit (Télédétection)",
            fontsize=11.2, fontweight='bold', color=c_navy_dark)
    ax.text(badge_x + 16, badge_y + 38, "• Student Engineer : Mohammed BOULOUD (1SIG - EHTP)",
            fontsize=10.2, fontweight='bold', color=c_text_main)
    ax.text(badge_x + 16, badge_y + 18, "• Professional Supervisor : Dr. Baderddine ALAOUI (DPRM / DGM)",
            fontsize=10.2, fontweight='bold', color=c_text_main)

    ax.text(left_x + 20, cnrm_y + 155, "• S/ Numerical Modeling (AROME-Maroc 1.3 km & ALADIN NWP)", fontsize=10.5, color=c_text_main)
    ax.text(left_x + 20, cnrm_y + 125, "• S/ Applied Models & Remote Sensing (Satellite Deep Learning)",
            fontsize=10.5, fontweight='bold', color=c_ehtp_terra)
    ax.text(left_x + 20, cnrm_y + 95,  "• S/ Atmospheric Research & Al-Ghait Cloud Seeding Program", fontsize=10.5, color=c_text_main)
    ax.text(left_x + 20, cnrm_y + 65,  "• S/ Climate Modeling & Mesoscale Atmospheric Dynamics", fontsize=10.5, color=c_text_main)
    ax.text(left_x + 20, cnrm_y + 35,  "• S/ Scientific Innovation, Peer-Reviewed Papers & Theses", fontsize=10.5, color=c_text_main)

    # DPRM Box 3: Information Systems Directorate (DSI) (Y: 875 to 1085)
    dsi_y = 875
    dsi_h = 210
    ax.add_patch(FancyBboxPatch((left_x, dsi_y), col_w, dsi_h, boxstyle="round,pad=0,rounding_size=6",
                                facecolor='#ffffff', edgecolor='#93c5fd', linewidth=1.5))
    ax.add_patch(FancyBboxPatch((left_x, dsi_y + dsi_h - 34), col_w, 34, boxstyle="round,pad=0,rounding_size=4",
                                facecolor='#eff6ff', edgecolor='#bfdbfe', linewidth=1.0))
    ax.text(left_x + 18, dsi_y + dsi_h - 17, "Information Systems Directorate (DSI)", fontsize=12.0, fontweight='bold', color=c_navy_brand)

    ax.text(left_x + 20, dsi_y + 145, "• S/ Meteorological Applications Development (Forecaster Tools)", fontsize=10.5, color=c_text_main)
    ax.text(left_x + 20, dsi_y + 116, "• S/ Telecommunications & Data Processing (GTS/WIS Nodes)", fontsize=10.5, color=c_text_main)
    ax.text(left_x + 20, dsi_y + 87,  "• S/ High-Performance Computing (HPC Cluster Infrastructure)", fontsize=10.5, color=c_text_main)
    ax.text(left_x + 20, dsi_y + 58,  "• S/ National Meteorological Database & Statistical IT Services", fontsize=10.5, color=c_text_main)
    ax.text(left_x + 20, dsi_y + 29,  "• S/ IT Infrastructure, Network Security & Dedicated Terminals", fontsize=10.5, color=c_text_main)

    # -------------------------------------------------------------------------
    # RIGHT PILLAR: DSO (DIRECTORATE OF OBSERVATION SYSTEMS)
    # -------------------------------------------------------------------------
    dso_hdr = FancyBboxPatch((right_x, 1690), col_w, 60, boxstyle="round,pad=0,rounding_size=6",
                              facecolor='#1e293b', edgecolor='#1e293b')
    ax.add_patch(dso_hdr)
    ax.text(right_x + col_w/2, 1730, "DIRECTORATE OF OBSERVATION SYSTEMS", ha='center', va='center',
            fontsize=13.0, fontweight='bold', color='#ffffff')
    ax.text(right_x + col_w/2, 1707, "(DSO)", ha='center', va='center',
            fontsize=13.0, fontweight='bold', color='#cbd5e1')

    # DSO Box 1: National Climate Center (CNC) (Y: 1475 to 1670)
    cnc_y = 1475
    cnc_h = 195
    ax.add_patch(FancyBboxPatch((right_x, cnc_y), col_w, cnc_h, boxstyle="round,pad=0,rounding_size=6",
                                facecolor='#ffffff', edgecolor='#cbd5e1', linewidth=1.5))
    ax.add_patch(FancyBboxPatch((right_x, cnc_y + cnc_h - 34), col_w, 34, boxstyle="round,pad=0,rounding_size=4",
                                facecolor='#f8fafc', edgecolor='#e2e8f0', linewidth=1.0))
    ax.text(right_x + 18, cnc_y + cnc_h - 17, "National Climate Center (CNC)", fontsize=12.0, fontweight='bold', color='#1e293b')

    ax.text(right_x + 20, cnc_y + 130, "• S/ National Climatological Data Bank (Centennial Historical Archive)", fontsize=10.5, color=c_text_main)
    ax.text(right_x + 20, cnc_y + 102, "• S/ Climate Studies & Climate Change (IPCC Scenarios & Modeling)", fontsize=10.5, color=c_text_main)
    ax.text(right_x + 20, cnc_y + 74,  "• S/ Operational Climate Coordination & Seasonal Bulletins", fontsize=10.5, color=c_text_main)
    ax.text(right_x + 20, cnc_y + 46,  "• S/ Sectoral Applications (Agrometeorology, Hydrology & Energy)", fontsize=10.5, color=c_text_main)
    ax.text(right_x + 20, cnc_y + 18,  "• S/ Air Quality Monitoring & Environmental Chemistry", fontsize=10.5, color=c_text_main)

    # DSO Box 2: Technical Affairs & Equipment (DATE) (Y: 1175 to 1455)
    date_y = 1175
    date_h = 280
    ax.add_patch(FancyBboxPatch((right_x, date_y), col_w, date_h, boxstyle="round,pad=0,rounding_size=6",
                                facecolor='#ffffff', edgecolor='#cbd5e1', linewidth=1.5))
    ax.add_patch(FancyBboxPatch((right_x, date_y + date_h - 34), col_w, 34, boxstyle="round,pad=0,rounding_size=4",
                                facecolor='#f8fafc', edgecolor='#e2e8f0', linewidth=1.0))
    ax.text(right_x + 18, date_y + date_h - 17, "Technical Affairs & Equipment Directorate", fontsize=12.0, fontweight='bold', color='#1e293b')

    ax.text(right_x + 20, date_y + 205, "• S/ Surface Observation Systems (156 Synoptic & Auto Stations)", fontsize=10.5, color=c_text_main)
    ax.text(right_x + 20, date_y + 172, "• S/ Upper-Air Sounding Systems (Radiosonde Sounding Network)", fontsize=10.5, color=c_text_main)
    ax.text(right_x + 20, date_y + 139, "• S/ Radar Meteorology Network (Doppler Radars across Kingdom)", fontsize=10.5, color=c_text_main)
    ax.text(right_x + 20, date_y + 106, "• S/ Satellite Earth Ground Station (Meteosat MSG/MTG Reception)", fontsize=10.5, color=c_text_main)
    ax.text(right_x + 20, date_y + 73,  "• S/ Metrology Laboratory, Instrument Calibration & Standards", fontsize=10.5, color=c_text_main)
    ax.text(right_x + 20, date_y + 40,  "• S/ Equipment Maintenance, Spare Parts Management & Logistics", fontsize=10.5, color=c_text_main)

    # DSO Box 3: Quality, Cooperation & Commercialization (DQCC) (Y: 875 to 1155)
    dqcc_y = 875
    dqcc_h = 280
    ax.add_patch(FancyBboxPatch((right_x, dqcc_y), col_w, dqcc_h, boxstyle="round,pad=0,rounding_size=6",
                                facecolor='#ffffff', edgecolor='#cbd5e1', linewidth=1.5))
    ax.add_patch(FancyBboxPatch((right_x, dqcc_y + dqcc_h - 34), col_w, 34, boxstyle="round,pad=0,rounding_size=4",
                                facecolor='#f8fafc', edgecolor='#e2e8f0', linewidth=1.0))
    ax.text(right_x + 18, dqcc_y + dqcc_h - 17, "Quality, Cooperation & Commercialization", fontsize=12.0, fontweight='bold', color='#1e293b')

    ax.text(right_x + 20, dqcc_y + 205, "• S/ Strategic Partnerships & Institutional Communication", fontsize=10.5, color=c_text_main)
    ax.text(right_x + 20, dqcc_y + 172, "• S/ Quality Management System (ISO 9001:2015 Continuous Audit)", fontsize=10.5, color=c_text_main)
    ax.text(right_x + 20, dqcc_y + 139, "• S/ Strategic Foresight & Institutional Transformation (Vision 2035)", fontsize=10.5, color=c_text_main)
    ax.text(right_x + 20, dqcc_y + 106, "• S/ Commercial Weather Products & Economic Valorization Services", fontsize=10.5, color=c_text_main)
    ax.text(right_x + 20, dqcc_y + 73,  "• S/ International Cooperation (WMO, EUMETSAT, ECMWF & ACMAD)", fontsize=10.5, color=c_text_main)
    ax.text(right_x + 20, dqcc_y + 40,  "• S/ Specialized Aeronautical & Maritime Meteorological Services", fontsize=10.5, color=c_text_main)

    # =========================================================================
    # LEVEL 3: DECONCENTRATED REGIONAL NETWORK (Y: 575 - 845)
    # =========================================================================
    # Vertical connector from DG to Regional Network
    ax.plot([750, 750], [1780, 850], color='#475569', lw=2.0)
    ax.annotate('', xy=(750, 835), xytext=(750, 850),
                arrowprops=dict(arrowstyle="-|>", color='#475569', lw=2.0, mutation_scale=12))

    # Regional Header Banner
    reg_hdr = FancyBboxPatch((50, 775), 1400, 52, boxstyle="round,pad=0,rounding_size=6",
                             facecolor=c_navy_dark, edgecolor=c_navy_dark)
    ax.add_patch(reg_hdr)
    ax.text(750, 807, "DECONCENTRATED TERRITORIAL NETWORK : 6 REGIONAL DIRECTORATES (DRMs)",
            ha='center', va='center', fontsize=13.0, fontweight='bold', color='#ffffff')
    ax.text(750, 788, "Decentralized Operational Watch, Ground Station Network & Supervision of 44 Provincial Centers (CPMs)",
            ha='center', va='center', fontsize=10.2, color='#94a3b8')

    # 6 Regional Directorates Cards (2 rows of 3 columns)
    drms = [
        ("DRM Centre-West", "Casablanca (HQ)", "Grand Casablanca-Settat • Coastal Hub"),
        ("DRM North-West", "Rabat", "Rabat-Salé-Kénitra & Gharb Plain"),
        ("DRM North-East", "Fès", "Fès-Meknès, Oriental & Rif Mountain Range"),
        ("DRM Centre-East", "Béni Mellal", "Béni Mellal-Khénifra & Atlas Basins"),
        ("DRM Centre", "Agadir", "Souss-Massa & Guelmim-Oued Noun"),
        ("DRM South", "Laâyoune", "Saharan Provinces (Laâyoune & Dakhla)"),
    ]

    col_xs = [50, 525, 1000]
    card_w = 450
    card_h = 75

    # Row 1 (Y: 685 to 760)
    for i in range(3):
        title, seat, desc = drms[i]
        x = col_xs[i]
        y = 685
        ax.add_patch(FancyBboxPatch((x, y), card_w, card_h, boxstyle="round,pad=0,rounding_size=6",
                                    facecolor='#ffffff', edgecolor='#94a3b8', linewidth=1.2))
        ax.add_patch(FancyBboxPatch((x, y + card_h - 26), card_w, 26, boxstyle="round,pad=0,rounding_size=4",
                                    facecolor='#f1f5f9', edgecolor='#cbd5e1', linewidth=0.8))
        ax.text(x + 12, y + card_h - 13, title, fontsize=11.2, fontweight='bold', color=c_navy_brand)
        ax.text(x + card_w - 12, y + card_h - 13, f"Seat: {seat}", ha='right', fontsize=9.8, fontweight='bold', color=c_ehtp_terra)
        ax.text(x + 12, y + 30, f"• Jurisdiction: {desc}", fontsize=9.5, color=c_text_main)
        ax.text(x + 12, y + 10, "• Territorial weather watch, radar ops & local alerts", fontsize=9.0, color=c_text_sub)

    # Row 2 (Y: 595 to 670)
    for i in range(3):
        title, seat, desc = drms[3 + i]
        x = col_xs[i]
        y = 595
        ax.add_patch(FancyBboxPatch((x, y), card_w, card_h, boxstyle="round,pad=0,rounding_size=6",
                                    facecolor='#ffffff', edgecolor='#94a3b8', linewidth=1.2))
        ax.add_patch(FancyBboxPatch((x, y + card_h - 26), card_w, 26, boxstyle="round,pad=0,rounding_size=4",
                                    facecolor='#f1f5f9', edgecolor='#cbd5e1', linewidth=0.8))
        ax.text(x + 12, y + card_h - 13, title, fontsize=11.2, fontweight='bold', color=c_navy_brand)
        ax.text(x + card_w - 12, y + card_h - 13, f"Seat: {seat}", ha='right', fontsize=9.8, fontweight='bold', color=c_ehtp_terra)
        ax.text(x + 12, y + 30, f"• Jurisdiction: {desc}", fontsize=9.5, color=c_text_main)
        ax.text(x + 12, y + 10, "• Territorial weather watch, radar ops & local alerts", fontsize=9.0, color=c_text_sub)

    # =========================================================================
    # LEVEL 4: INTERNSHIP OPERATIONAL PIPELINE LINK (Y: 345 - 565)
    # =========================================================================
    flow_y = 345
    flow_h = 220
    ax.add_patch(FancyBboxPatch((50, flow_y), 1400, flow_h, boxstyle="round,pad=0,rounding_size=6",
                                facecolor='#fffdfa', edgecolor=c_ehtp_terra, linewidth=2.0))
    ax.add_patch(FancyBboxPatch((50, flow_y + flow_h - 36), 1400, 36, boxstyle="round,pad=0,rounding_size=4",
                                facecolor=c_ehtp_terra, edgecolor=c_ehtp_terra))
    ax.text(70, flow_y + flow_h - 18, "OPERATIONAL CROSS-DIRECTORATE DATA PIPELINE & INTERNSHIP MISSION",
            fontsize=12.0, fontweight='bold', color='#ffffff')

    # 3 Process Cards inside Level 4
    p_w = 430
    p_h = 145
    p_y = flow_y + 20
    p_xs = [65, 535, 1005]

    # Stage 1: Ingestion
    ax.add_patch(FancyBboxPatch((p_xs[0], p_y), p_w, p_h, boxstyle="round,pad=0,rounding_size=6",
                                facecolor='#ffffff', edgecolor='#cbd5e1', linewidth=1.2))
    ax.add_patch(FancyBboxPatch((p_xs[0], p_y + p_h - 28), p_w, 28, boxstyle="round,pad=0,rounding_size=4",
                                facecolor='#eff6ff', edgecolor='#bfdbfe', linewidth=0.8))
    ax.text(p_xs[0] + 12, p_y + p_h - 14, "1. INGESTION : DSO Ground Stations", fontsize=10.8, fontweight='bold', color=c_navy_brand)
    ax.text(p_xs[0] + 12, p_y + 92, "• Casablanca Earth Ground Station receives", fontsize=10.0, color=c_text_main)
    ax.text(p_xs[0] + 12, p_y + 72, "  geostationary Meteosat MSG SEVIRI feed.", fontsize=10.0, color=c_text_main)
    ax.text(p_xs[0] + 12, p_y + 50, "• Convection RGB composites generated at", fontsize=10.0, color=c_text_main)
    ax.text(p_xs[0] + 12, p_y + 30, "  15-min cadence across Moroccan airspace.", fontsize=10.0, color=c_text_main)
    ax.text(p_xs[0] + 12, p_y + 10, "• Stored in multi-terabyte operational archives.", fontsize=9.5, color=c_text_sub)

    # Stage 2: Deep Learning Research (Internship Focus)
    ax.add_patch(FancyBboxPatch((p_xs[1], p_y), p_w, p_h, boxstyle="round,pad=0,rounding_size=6",
                                facecolor='#fef3c7', edgecolor=c_ehtp_ochre, linewidth=1.8))
    ax.add_patch(FancyBboxPatch((p_xs[1], p_y + p_h - 28), p_w, 28, boxstyle="round,pad=0,rounding_size=4",
                                facecolor=c_ehtp_ochre, edgecolor=c_ehtp_ochre, linewidth=0.8))
    ax.text(p_xs[1] + 12, p_y + p_h - 14, "2. MODELING : CNRM Research (SIP)", fontsize=10.8, fontweight='bold', color='#78350f')
    ax.text(p_xs[1] + 12, p_y + 92, "• Mohammed BOULOUD (EHTP - 1SIG)", fontsize=10.0, fontweight='bold', color=c_navy_dark)
    ax.text(p_xs[1] + 12, p_y + 72, "  supervised by Dr. Baderddine ALAOUI.", fontsize=10.0, color=c_text_main)
    ax.text(p_xs[1] + 12, p_y + 50, "• ConvLSTM Baseline (488k parameters) vs.", fontsize=10.0, color=c_text_main)
    ax.text(p_xs[1] + 12, p_y + 30, "  PredNet Predictive Coding (13.2M params).", fontsize=10.0, color=c_text_main)
    ax.text(p_xs[1] + 12, p_y + 10, "• Multi-step nowcasting out to +12h lead time.", fontsize=9.5, fontweight='bold', color=c_ehtp_terra)

    # Stage 3: Operational Forecaster Delivery
    ax.add_patch(FancyBboxPatch((p_xs[2], p_y), p_w, p_h, boxstyle="round,pad=0,rounding_size=6",
                                facecolor='#ffffff', edgecolor='#cbd5e1', linewidth=1.2))
    ax.add_patch(FancyBboxPatch((p_xs[2], p_y + p_h - 28), p_w, 28, boxstyle="round,pad=0,rounding_size=4",
                                facecolor='#eff6ff', edgecolor='#bfdbfe', linewidth=0.8))
    ax.text(p_xs[2] + 12, p_y + p_h - 14, "3. DELIVERY : CNP & DRM Forecasters", fontsize=10.8, fontweight='bold', color=c_navy_brand)
    ax.text(p_xs[2] + 12, p_y + 92, "• Forecast probability maps delivered to", fontsize=10.0, color=c_text_main)
    ax.text(p_xs[2] + 12, p_y + 72, "  operational forecaster SYNERGIE screens.", fontsize=10.0, color=c_text_main)
    ax.text(p_xs[2] + 12, p_y + 50, "• Early vigilance color alerts (Orange/Red)", fontsize=10.0, color=c_text_main)
    ax.text(p_xs[2] + 12, p_y + 30, "  dispatched to Civil Protection authorities.", fontsize=10.0, color=c_text_main)
    ax.text(p_xs[2] + 12, p_y + 10, "• Protection of vulnerable watershed basins.", fontsize=9.5, color=c_text_sub)

    # Process Arrows between stages
    ax.annotate('', xy=(530, p_y + p_h/2), xytext=(500, p_y + p_h/2),
                arrowprops=dict(arrowstyle="-|>", color=c_ehtp_terra, lw=2.2, mutation_scale=14))
    ax.annotate('', xy=(1000, p_y + p_h/2), xytext=(970, p_y + p_h/2),
                arrowprops=dict(arrowstyle="-|>", color=c_ehtp_terra, lw=2.2, mutation_scale=14))

    # =========================================================================
    # LEVEL 5: STATUTORY FOOTER (Y: 55 - 315)
    # =========================================================================
    ftr_y = 65
    ftr_h = 245
    ax.add_patch(FancyBboxPatch((50, ftr_y), 1400, ftr_h, boxstyle="round,pad=0,rounding_size=6",
                                facecolor=c_navy_dark, edgecolor='#000000', linewidth=1.2))

    ax.text(750, ftr_y + 205, "DIRECTION GÉNÉRALE DE LA MÉTÉOROLOGIE (DGM / MAROCMÉTÉO) — ORGANIZATIONAL PROFILE",
            ha='center', va='center', fontsize=12.2, fontweight='bold', color='#ffffff')
    ax.text(750, ftr_y + 180, "Statutory Framework established pursuant to Executive Decree No. 2.19.1094 of 26 February 2020  •  Ministry of Equipment and Water",
            ha='center', va='center', fontsize=10.2, color='#94a3b8')

    ax.plot([80, 1420], [ftr_y + 155, ftr_y + 155], color='#334155', lw=1.0)

    # Key Institutional Summary Columns inside Footer
    f_cols = [
        ("Institutional Mandate", [
            "• National meteorological & climate authority of Morocco",
            "• Representation within World Meteorological Organization (WMO)",
            "• 24/7 protection of life, civil protection alerts & aviation safety",
        ]),
        ("National Operational Scale", [
            "• 2 Central Technical Directorates (DPRM & DSO)",
            "• 6 Deconcentrated Regional Directorates (DRMs)",
            "• 44 Provincial Centers (CPMs) & 156 Automated Stations",
        ]),
        ("Research & Innovation", [
            "• Applied Research Unit (CNRM) leading AI & NWP",
            "• High-Performance Computing (AROME-Morocco 1.3 km)",
            "• Host Institution for EHTP Engineering Internships",
        ])
    ]

    for c_idx, (c_title, c_items) in enumerate(f_cols):
        c_x = 80 + c_idx * 460
        ax.text(c_x, ftr_y + 130, c_title, fontsize=10.8, fontweight='bold', color=c_ehtp_ochre)
        for it_idx, item in enumerate(c_items):
            ax.text(c_x, ftr_y + 98 - it_idx * 24, item, fontsize=9.2, color='#cbd5e1')

    # Save
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight', pad_inches=0.1)
    plt.close()
    print(f"Generated clean official DGM organigram at {output_path}")

if __name__ == '__main__':
    draw_official_dgm_organigram('/home/bld/.gemini/antigravity-cli/brain/e4b4e0dc-9532-4807-bbe5-9c4a5c3f83b3/scratch/official_dgm_organigram.png')
