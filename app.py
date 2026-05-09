import io
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px

st.set_page_config(
    page_title="Simulador de Validación de Presupuesto Digital",
    layout="wide"
)

st.title("Simulador de Validación de Plan de Presupuesto Digital")


# =====================================================
# CONSTANTES DE COMPORTAMIENTO DE MERCADO
# =====================================================

# Tráfico relativo por día de semana (Lunes=0 … Domingo=6)
# B2C típico: pico martes–miércoles, caída fin de semana
DOW_TRAFFIC = [1.00, 1.10, 1.15, 1.10, 1.05, 0.75, 0.65]
DOW_LABELS   = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]

# Días hasta que el algoritmo alcanza rendimiento pleno (learning phase)
LEARNING_DAYS = {"Google Ads": 7, "Meta Ads": 14, "TikTok Ads": 10}

# Caída máxima de CTR por saturación creativa al final de la campaña
FATIGA_MAX = {"Google Ads": 0.15, "Meta Ads": 0.32, "TikTok Ads": 0.38}

# Probabilidad de que un competidor puje en una subasta dada
PROB_PARTICIPACION_COMP = 0.82


# =====================================================
# DATOS POR DEFECTO
# =====================================================

DEFAULT_PLAN = pd.DataFrame([
    {
        "marca": "Mi Marca", "plataforma": "Google Ads",
        "campaña": "Búsqueda - Brand", "objetivo": "conversión",
        "presupuesto": 2000.0, "dias": 30,
        "puja_base": 0.80, "ctr_esperado": 0.035, "cvr_esperado": 0.040,
        "tasa_cierre": 0.20, "ticket_promedio": 250.0,
        "quality_score": 7.0, "calidad_creativa": 1.2, "engagement": 1.0,
    },
    {
        "marca": "Mi Marca", "plataforma": "Meta Ads",
        "campaña": "Lead Gen - Intereses", "objetivo": "conversión",
        "presupuesto": 3000.0, "dias": 30,
        "puja_base": 0.45, "ctr_esperado": 0.015, "cvr_esperado": 0.060,
        "tasa_cierre": 0.15, "ticket_promedio": 250.0,
        "quality_score": 6.0, "calidad_creativa": 1.3, "engagement": 1.2,
    },
    {
        "marca": "Mi Marca", "plataforma": "TikTok Ads",
        "campaña": "Awareness - Video", "objetivo": "alcance",
        "presupuesto": 1500.0, "dias": 30,
        "puja_base": 0.30, "ctr_esperado": 0.010, "cvr_esperado": 0.030,
        "tasa_cierre": 0.10, "ticket_promedio": 250.0,
        "quality_score": 5.0, "calidad_creativa": 1.4, "engagement": 1.5,
    },
])

DEFAULT_COMPETIDORES = pd.DataFrame([
    {"competidor": "CompG-Lider",  "plataforma": "Google Ads", "puja_base": 0.90, "presupuesto_estimado": 2500.0, "quality_score": 8.0, "calidad_creativa": 1.1, "engagement": 1.0, "ctr_estimado": 0.030, "cvr_estimado": 0.035, "fuerza_marca": 1.2},
    {"competidor": "CompG-Medio",  "plataforma": "Google Ads", "puja_base": 0.70, "presupuesto_estimado": 1800.0, "quality_score": 6.0, "calidad_creativa": 1.0, "engagement": 1.0, "ctr_estimado": 0.025, "cvr_estimado": 0.030, "fuerza_marca": 1.0},
    {"competidor": "CompG-Chico",  "plataforma": "Google Ads", "puja_base": 0.55, "presupuesto_estimado": 1000.0, "quality_score": 5.0, "calidad_creativa": 0.9, "engagement": 1.0, "ctr_estimado": 0.020, "cvr_estimado": 0.025, "fuerza_marca": 0.8},
    {"competidor": "CompM-Lider",  "plataforma": "Meta Ads",   "puja_base": 0.52, "presupuesto_estimado": 3500.0, "quality_score": 7.0, "calidad_creativa": 1.3, "engagement": 1.3, "ctr_estimado": 0.018, "cvr_estimado": 0.055, "fuerza_marca": 1.3},
    {"competidor": "CompM-Medio",  "plataforma": "Meta Ads",   "puja_base": 0.40, "presupuesto_estimado": 2000.0, "quality_score": 6.0, "calidad_creativa": 1.1, "engagement": 1.1, "ctr_estimado": 0.014, "cvr_estimado": 0.045, "fuerza_marca": 1.0},
    {"competidor": "CompM-Chico",  "plataforma": "Meta Ads",   "puja_base": 0.33, "presupuesto_estimado": 1200.0, "quality_score": 5.0, "calidad_creativa": 0.9, "engagement": 1.0, "ctr_estimado": 0.012, "cvr_estimado": 0.040, "fuerza_marca": 0.9},
    {"competidor": "CompTT-Lider", "plataforma": "TikTok Ads", "puja_base": 0.36, "presupuesto_estimado": 2000.0, "quality_score": 6.0, "calidad_creativa": 1.5, "engagement": 1.6, "ctr_estimado": 0.012, "cvr_estimado": 0.025, "fuerza_marca": 1.1},
    {"competidor": "CompTT-Chico", "plataforma": "TikTok Ads", "puja_base": 0.26, "presupuesto_estimado": 1000.0, "quality_score": 5.0, "calidad_creativa": 1.2, "engagement": 1.3, "ctr_estimado": 0.009, "cvr_estimado": 0.020, "fuerza_marca": 0.9},
])

DEFAULT_MERCADO = pd.DataFrame([
    {"plataforma": "Google Ads",  "subastas_diarias": 200, "cpc_promedio": 0.75, "cpm_promedio": 6.0, "ctr_promedio": 0.028, "cvr_promedio": 0.032, "nivel_competencia": "alto",  "ruido": 0.18},
    {"plataforma": "Meta Ads",    "subastas_diarias": 300, "cpc_promedio": 0.45, "cpm_promedio": 4.0, "ctr_promedio": 0.015, "cvr_promedio": 0.050, "nivel_competencia": "medio", "ruido": 0.20},
    {"plataforma": "TikTok Ads",  "subastas_diarias": 250, "cpc_promedio": 0.30, "cpm_promedio": 2.5, "ctr_promedio": 0.010, "cvr_promedio": 0.025, "nivel_competencia": "medio", "ruido": 0.22},
])


# =====================================================
# CASOS DE USO PREDEFINIDOS
# =====================================================

CASOS = {

    # ── 1. E-commerce de Tecnología ──────────────────────────────────────────
    "🛒 E-commerce Tecnología — TechZone": {
        "descripcion": "Tienda online de tecnología compitiendo en temporada alta (Cyber Wow).",
        "plan": pd.DataFrame([
            {"marca": "TechZone", "plataforma": "Google Ads",  "campaña": "Búsqueda - Laptops y Smartphones", "objetivo": "conversión", "presupuesto": 4000.0, "dias": 30, "puja_base": 1.20, "ctr_esperado": 0.042, "cvr_esperado": 0.030, "tasa_cierre": 0.80, "ticket_promedio": 720.0, "quality_score": 8.0, "calidad_creativa": 1.1, "engagement": 1.0},
            {"marca": "TechZone", "plataforma": "Meta Ads",    "campaña": "Remarketing - Carrito Abandonado",  "objetivo": "conversión", "presupuesto": 3500.0, "dias": 30, "puja_base": 0.55, "ctr_esperado": 0.025, "cvr_esperado": 0.065, "tasa_cierre": 0.75, "ticket_promedio": 720.0, "quality_score": 7.0, "calidad_creativa": 1.4, "engagement": 1.2},
            {"marca": "TechZone", "plataforma": "TikTok Ads",  "campaña": "Awareness - Ofertas Flash",         "objetivo": "tráfico",    "presupuesto": 2500.0, "dias": 30, "puja_base": 0.32, "ctr_esperado": 0.018, "cvr_esperado": 0.022, "tasa_cierre": 0.60, "ticket_promedio": 720.0, "quality_score": 5.0, "calidad_creativa": 1.5, "engagement": 1.6},
        ]),
        "competidores": pd.DataFrame([
            {"competidor": "Falabella.com",   "plataforma": "Google Ads",  "puja_base": 1.50, "presupuesto_estimado": 8000.0, "quality_score": 9.0, "calidad_creativa": 1.2, "engagement": 1.1, "ctr_estimado": 0.045, "cvr_estimado": 0.032, "fuerza_marca": 1.8},
            {"competidor": "Ripley.com.pe",   "plataforma": "Google Ads",  "puja_base": 1.35, "presupuesto_estimado": 7000.0, "quality_score": 8.0, "calidad_creativa": 1.1, "engagement": 1.0, "ctr_estimado": 0.038, "cvr_estimado": 0.028, "fuerza_marca": 1.6},
            {"competidor": "Linio.pe",        "plataforma": "Google Ads",  "puja_base": 1.10, "presupuesto_estimado": 4000.0, "quality_score": 7.0, "calidad_creativa": 1.0, "engagement": 1.0, "ctr_estimado": 0.030, "cvr_estimado": 0.022, "fuerza_marca": 1.2},
            {"competidor": "Falabella.com",   "plataforma": "Meta Ads",    "puja_base": 0.65, "presupuesto_estimado": 7000.0, "quality_score": 8.0, "calidad_creativa": 1.5, "engagement": 1.4, "ctr_estimado": 0.028, "cvr_estimado": 0.070, "fuerza_marca": 1.8},
            {"competidor": "Ripley.com.pe",   "plataforma": "Meta Ads",    "puja_base": 0.58, "presupuesto_estimado": 6000.0, "quality_score": 7.0, "calidad_creativa": 1.3, "engagement": 1.3, "ctr_estimado": 0.024, "cvr_estimado": 0.060, "fuerza_marca": 1.6},
            {"competidor": "MercadoLibre.pe", "plataforma": "Meta Ads",    "puja_base": 0.50, "presupuesto_estimado": 5000.0, "quality_score": 7.0, "calidad_creativa": 1.2, "engagement": 1.2, "ctr_estimado": 0.022, "cvr_estimado": 0.055, "fuerza_marca": 1.4},
            {"competidor": "Samsung Peru",    "plataforma": "TikTok Ads",  "puja_base": 0.40, "presupuesto_estimado": 4000.0, "quality_score": 7.0, "calidad_creativa": 1.7, "engagement": 1.8, "ctr_estimado": 0.022, "cvr_estimado": 0.025, "fuerza_marca": 1.5},
            {"competidor": "Lenovo Peru",     "plataforma": "TikTok Ads",  "puja_base": 0.33, "presupuesto_estimado": 2500.0, "quality_score": 6.0, "calidad_creativa": 1.4, "engagement": 1.5, "ctr_estimado": 0.018, "cvr_estimado": 0.020, "fuerza_marca": 1.2},
        ]),
        "mercado": pd.DataFrame([
            {"plataforma": "Google Ads",  "subastas_diarias": 300, "cpc_promedio": 1.05, "cpm_promedio": 9.0,  "ctr_promedio": 0.035, "cvr_promedio": 0.025, "nivel_competencia": "muy alto", "ruido": 0.20},
            {"plataforma": "Meta Ads",    "subastas_diarias": 350, "cpc_promedio": 0.50, "cpm_promedio": 5.5,  "ctr_promedio": 0.022, "cvr_promedio": 0.055, "nivel_competencia": "alto",     "ruido": 0.22},
            {"plataforma": "TikTok Ads",  "subastas_diarias": 280, "cpc_promedio": 0.30, "cpm_promedio": 3.0,  "ctr_promedio": 0.016, "cvr_promedio": 0.018, "nivel_competencia": "medio",    "ruido": 0.25},
        ]),
    },

    # ── 2. Universidad — Generación de Leads ────────────────────────────────
    "🎓 Universidad — U. San Andrés": {
        "descripcion": "Universidad privada captando postulantes para admisión 2025 (45 días).",
        "plan": pd.DataFrame([
            {"marca": "U. San Andres", "plataforma": "Google Ads",  "campaña": "Busqueda - Admision 2025",       "objetivo": "leads",   "presupuesto": 4000.0, "dias": 45, "puja_base": 1.40, "ctr_esperado": 0.038, "cvr_esperado": 0.055, "tasa_cierre": 0.07, "ticket_promedio": 12000.0, "quality_score": 7.0, "calidad_creativa": 1.1, "engagement": 1.0},
            {"marca": "U. San Andres", "plataforma": "Meta Ads",    "campaña": "Captacion - Jovenes 17-22 anos", "objetivo": "leads",   "presupuesto": 3500.0, "dias": 45, "puja_base": 0.42, "ctr_esperado": 0.014, "cvr_esperado": 0.048, "tasa_cierre": 0.06, "ticket_promedio": 12000.0, "quality_score": 6.0, "calidad_creativa": 1.3, "engagement": 1.1},
            {"marca": "U. San Andres", "plataforma": "TikTok Ads",  "campaña": "Campus Life - Gen Z",            "objetivo": "alcance", "presupuesto": 2000.0, "dias": 45, "puja_base": 0.28, "ctr_esperado": 0.012, "cvr_esperado": 0.030, "tasa_cierre": 0.04, "ticket_promedio": 12000.0, "quality_score": 5.0, "calidad_creativa": 1.4, "engagement": 1.4},
        ]),
        "competidores": pd.DataFrame([
            {"competidor": "UPC",    "plataforma": "Google Ads",  "puja_base": 1.60, "presupuesto_estimado": 6000.0, "quality_score": 8.0, "calidad_creativa": 1.3, "engagement": 1.1, "ctr_estimado": 0.042, "cvr_estimado": 0.060, "fuerza_marca": 1.5},
            {"competidor": "UPN",    "plataforma": "Google Ads",  "puja_base": 1.45, "presupuesto_estimado": 5500.0, "quality_score": 7.0, "calidad_creativa": 1.2, "engagement": 1.0, "ctr_estimado": 0.038, "cvr_estimado": 0.055, "fuerza_marca": 1.3},
            {"competidor": "USMP",   "plataforma": "Google Ads",  "puja_base": 1.20, "presupuesto_estimado": 4000.0, "quality_score": 7.0, "calidad_creativa": 1.1, "engagement": 1.0, "ctr_estimado": 0.032, "cvr_estimado": 0.048, "fuerza_marca": 1.2},
            {"competidor": "UPC",    "plataforma": "Meta Ads",    "puja_base": 0.50, "presupuesto_estimado": 5000.0, "quality_score": 8.0, "calidad_creativa": 1.4, "engagement": 1.2, "ctr_estimado": 0.018, "cvr_estimado": 0.052, "fuerza_marca": 1.5},
            {"competidor": "UPN",    "plataforma": "Meta Ads",    "puja_base": 0.44, "presupuesto_estimado": 4500.0, "quality_score": 7.0, "calidad_creativa": 1.3, "engagement": 1.1, "ctr_estimado": 0.015, "cvr_estimado": 0.045, "fuerza_marca": 1.3},
            {"competidor": "Senati", "plataforma": "Meta Ads",    "puja_base": 0.35, "presupuesto_estimado": 2500.0, "quality_score": 6.0, "calidad_creativa": 1.1, "engagement": 1.0, "ctr_estimado": 0.012, "cvr_estimado": 0.038, "fuerza_marca": 1.1},
            {"competidor": "UPC",    "plataforma": "TikTok Ads",  "puja_base": 0.35, "presupuesto_estimado": 3000.0, "quality_score": 7.0, "calidad_creativa": 1.5, "engagement": 1.5, "ctr_estimado": 0.015, "cvr_estimado": 0.035, "fuerza_marca": 1.5},
            {"competidor": "Tecsup", "plataforma": "TikTok Ads",  "puja_base": 0.26, "presupuesto_estimado": 1800.0, "quality_score": 6.0, "calidad_creativa": 1.3, "engagement": 1.3, "ctr_estimado": 0.012, "cvr_estimado": 0.028, "fuerza_marca": 1.1},
        ]),
        "mercado": pd.DataFrame([
            {"plataforma": "Google Ads",  "subastas_diarias": 180, "cpc_promedio": 1.25, "cpm_promedio": 8.0,  "ctr_promedio": 0.034, "cvr_promedio": 0.050, "nivel_competencia": "alto",  "ruido": 0.18},
            {"plataforma": "Meta Ads",    "subastas_diarias": 250, "cpc_promedio": 0.40, "cpm_promedio": 3.5,  "ctr_promedio": 0.013, "cvr_promedio": 0.042, "nivel_competencia": "alto",  "ruido": 0.20},
            {"plataforma": "TikTok Ads",  "subastas_diarias": 220, "cpc_promedio": 0.25, "cpm_promedio": 2.0,  "ctr_promedio": 0.011, "cvr_promedio": 0.025, "nivel_competencia": "medio", "ruido": 0.22},
        ]),
    },

    # ── 3. Eventos — Venta de Tickets ────────────────────────────────────────
    "🎵 Eventos — Lima Fest 2025": {
        "descripcion": "Promotora vendiendo entradas para festival de música (21 días pre-evento).",
        "plan": pd.DataFrame([
            {"marca": "Lima Fest 2025", "plataforma": "Google Ads",  "campaña": "Busqueda - Comprar Entradas", "objetivo": "conversión", "presupuesto": 3000.0, "dias": 21, "puja_base": 0.85, "ctr_esperado": 0.050, "cvr_esperado": 0.045, "tasa_cierre": 0.72, "ticket_promedio": 185.0, "quality_score": 7.0, "calidad_creativa": 1.2, "engagement": 1.0},
            {"marca": "Lima Fest 2025", "plataforma": "Meta Ads",    "campaña": "Hype - Fans del Artista",     "objetivo": "conversión", "presupuesto": 3000.0, "dias": 21, "puja_base": 0.48, "ctr_esperado": 0.022, "cvr_esperado": 0.055, "tasa_cierre": 0.65, "ticket_promedio": 185.0, "quality_score": 6.0, "calidad_creativa": 1.5, "engagement": 1.3},
            {"marca": "Lima Fest 2025", "plataforma": "TikTok Ads",  "campaña": "Viral - Preventa Flash",      "objetivo": "conversión", "presupuesto": 2000.0, "dias": 21, "puja_base": 0.35, "ctr_esperado": 0.030, "cvr_esperado": 0.040, "tasa_cierre": 0.60, "ticket_promedio": 185.0, "quality_score": 5.0, "calidad_creativa": 1.7, "engagement": 1.8},
        ]),
        "competidores": pd.DataFrame([
            {"competidor": "Joinnus",        "plataforma": "Google Ads",  "puja_base": 1.00, "presupuesto_estimado": 4000.0, "quality_score": 8.0, "calidad_creativa": 1.2, "engagement": 1.0, "ctr_estimado": 0.055, "cvr_estimado": 0.048, "fuerza_marca": 1.4},
            {"competidor": "Teleticket",     "plataforma": "Google Ads",  "puja_base": 0.90, "presupuesto_estimado": 3500.0, "quality_score": 8.0, "calidad_creativa": 1.1, "engagement": 1.0, "ctr_estimado": 0.048, "cvr_estimado": 0.042, "fuerza_marca": 1.5},
            {"competidor": "Evento Rival A", "plataforma": "Google Ads",  "puja_base": 0.75, "presupuesto_estimado": 2500.0, "quality_score": 6.0, "calidad_creativa": 1.0, "engagement": 1.0, "ctr_estimado": 0.040, "cvr_estimado": 0.035, "fuerza_marca": 1.0},
            {"competidor": "Joinnus",        "plataforma": "Meta Ads",    "puja_base": 0.55, "presupuesto_estimado": 3500.0, "quality_score": 7.0, "calidad_creativa": 1.4, "engagement": 1.3, "ctr_estimado": 0.026, "cvr_estimado": 0.058, "fuerza_marca": 1.4},
            {"competidor": "Evento Rival B", "plataforma": "Meta Ads",    "puja_base": 0.45, "presupuesto_estimado": 2800.0, "quality_score": 6.0, "calidad_creativa": 1.3, "engagement": 1.2, "ctr_estimado": 0.022, "cvr_estimado": 0.050, "fuerza_marca": 1.0},
            {"competidor": "Teleticket",     "plataforma": "Meta Ads",    "puja_base": 0.40, "presupuesto_estimado": 3000.0, "quality_score": 7.0, "calidad_creativa": 1.2, "engagement": 1.2, "ctr_estimado": 0.020, "cvr_estimado": 0.048, "fuerza_marca": 1.5},
            {"competidor": "Joinnus",        "plataforma": "TikTok Ads",  "puja_base": 0.42, "presupuesto_estimado": 2000.0, "quality_score": 6.0, "calidad_creativa": 1.6, "engagement": 1.7, "ctr_estimado": 0.032, "cvr_estimado": 0.042, "fuerza_marca": 1.4},
            {"competidor": "Evento Rival C", "plataforma": "TikTok Ads",  "puja_base": 0.32, "presupuesto_estimado": 1500.0, "quality_score": 5.0, "calidad_creativa": 1.4, "engagement": 1.5, "ctr_estimado": 0.025, "cvr_estimado": 0.035, "fuerza_marca": 0.9},
        ]),
        "mercado": pd.DataFrame([
            {"plataforma": "Google Ads",  "subastas_diarias": 220, "cpc_promedio": 0.75, "cpm_promedio": 6.5,  "ctr_promedio": 0.044, "cvr_promedio": 0.040, "nivel_competencia": "alto",  "ruido": 0.20},
            {"plataforma": "Meta Ads",    "subastas_diarias": 320, "cpc_promedio": 0.42, "cpm_promedio": 4.5,  "ctr_promedio": 0.020, "cvr_promedio": 0.050, "nivel_competencia": "medio", "ruido": 0.22},
            {"plataforma": "TikTok Ads",  "subastas_diarias": 300, "cpc_promedio": 0.30, "cpm_promedio": 2.8,  "ctr_promedio": 0.028, "cvr_promedio": 0.038, "nivel_competencia": "medio", "ruido": 0.28},
        ]),
    },

    # ── 4. Clínica — Citas Médicas ────────────────────────────────────────────
    "🏥 Clinica — Vida Sana": {
        "descripcion": "Clínica privada generando citas médicas via campañas digitales.",
        "plan": pd.DataFrame([
            {"marca": "Clinica Vida Sana", "plataforma": "Google Ads",  "campaña": "Busqueda - Especialidades Medicas",    "objetivo": "conversión", "presupuesto": 2800.0, "dias": 30, "puja_base": 2.50, "ctr_esperado": 0.045, "cvr_esperado": 0.068, "tasa_cierre": 0.40, "ticket_promedio": 130.0, "quality_score": 7.0, "calidad_creativa": 1.0, "engagement": 1.0},
            {"marca": "Clinica Vida Sana", "plataforma": "Meta Ads",    "campaña": "Salud Familiar - Padres 30-55 anos",   "objetivo": "leads",      "presupuesto": 1800.0, "dias": 30, "puja_base": 0.38, "ctr_esperado": 0.010, "cvr_esperado": 0.042, "tasa_cierre": 0.30, "ticket_promedio": 130.0, "quality_score": 6.0, "calidad_creativa": 1.1, "engagement": 1.0},
            {"marca": "Clinica Vida Sana", "plataforma": "TikTok Ads",  "campaña": "Bienestar - Chequeos Preventivos",    "objetivo": "alcance",    "presupuesto":  900.0, "dias": 30, "puja_base": 0.22, "ctr_esperado": 0.008, "cvr_esperado": 0.025, "tasa_cierre": 0.20, "ticket_promedio": 130.0, "quality_score": 4.0, "calidad_creativa": 1.0, "engagement": 1.1},
        ]),
        "competidores": pd.DataFrame([
            {"competidor": "Cl. Ricardo Palma", "plataforma": "Google Ads",  "puja_base": 2.80, "presupuesto_estimado": 4000.0, "quality_score": 8.0, "calidad_creativa": 1.1, "engagement": 1.0, "ctr_estimado": 0.048, "cvr_estimado": 0.072, "fuerza_marca": 1.6},
            {"competidor": "Cl. Javier Prado",  "plataforma": "Google Ads",  "puja_base": 2.60, "presupuesto_estimado": 3500.0, "quality_score": 7.0, "calidad_creativa": 1.0, "engagement": 1.0, "ctr_estimado": 0.042, "cvr_estimado": 0.065, "fuerza_marca": 1.4},
            {"competidor": "Oncosalud",          "plataforma": "Google Ads",  "puja_base": 2.20, "presupuesto_estimado": 5000.0, "quality_score": 8.0, "calidad_creativa": 1.2, "engagement": 1.1, "ctr_estimado": 0.050, "cvr_estimado": 0.075, "fuerza_marca": 1.7},
            {"competidor": "Cl. Ricardo Palma", "plataforma": "Meta Ads",    "puja_base": 0.45, "presupuesto_estimado": 3000.0, "quality_score": 7.0, "calidad_creativa": 1.2, "engagement": 1.1, "ctr_estimado": 0.012, "cvr_estimado": 0.045, "fuerza_marca": 1.6},
            {"competidor": "San Pablo",          "plataforma": "Meta Ads",    "puja_base": 0.40, "presupuesto_estimado": 2500.0, "quality_score": 7.0, "calidad_creativa": 1.1, "engagement": 1.0, "ctr_estimado": 0.011, "cvr_estimado": 0.040, "fuerza_marca": 1.3},
            {"competidor": "Salud Plus",         "plataforma": "Meta Ads",    "puja_base": 0.32, "presupuesto_estimado": 1500.0, "quality_score": 5.0, "calidad_creativa": 0.9, "engagement": 0.9, "ctr_estimado": 0.009, "cvr_estimado": 0.035, "fuerza_marca": 0.9},
            {"competidor": "EsSalud Digital",    "plataforma": "TikTok Ads",  "puja_base": 0.28, "presupuesto_estimado": 1200.0, "quality_score": 5.0, "calidad_creativa": 1.1, "engagement": 1.2, "ctr_estimado": 0.010, "cvr_estimado": 0.028, "fuerza_marca": 1.4},
            {"competidor": "Doctoralia",         "plataforma": "TikTok Ads",  "puja_base": 0.25, "presupuesto_estimado": 1000.0, "quality_score": 5.0, "calidad_creativa": 1.2, "engagement": 1.3, "ctr_estimado": 0.009, "cvr_estimado": 0.025, "fuerza_marca": 1.1},
        ]),
        "mercado": pd.DataFrame([
            {"plataforma": "Google Ads",  "subastas_diarias": 150, "cpc_promedio": 2.20, "cpm_promedio": 12.0, "ctr_promedio": 0.040, "cvr_promedio": 0.060, "nivel_competencia": "muy alto", "ruido": 0.22},
            {"plataforma": "Meta Ads",    "subastas_diarias": 200, "cpc_promedio": 0.38, "cpm_promedio":  3.8, "ctr_promedio": 0.010, "cvr_promedio": 0.038, "nivel_competencia": "medio",    "ruido": 0.20},
            {"plataforma": "TikTok Ads",  "subastas_diarias": 180, "cpc_promedio": 0.22, "cpm_promedio":  2.0, "ctr_promedio": 0.008, "cvr_promedio": 0.022, "nivel_competencia": "bajo",     "ruido": 0.22},
        ]),
    },
}

# Benchmarks de referencia por sector para orientar al estudiante
BENCHMARKS = pd.DataFrame([
    {"Sector":          "E-commerce",  "CTR Google": "3–5 %",  "CTR Meta": "1.5–3 %", "CTR TikTok": "1–2 %",  "CVR Google": "2–4 %",  "CVR Meta": "5–8 %",  "CPC Google (S/)": "0.80–1.50", "Ticket típico (S/)": "200–1 000", "Tasa cierre": "70–90 %", "ROAS objetivo": "≥ 3×"},
    {"Sector":       "Universidad",    "CTR Google": "3–5 %",  "CTR Meta": "1–2 %",   "CTR TikTok": "0.8–1.5 %","CVR Google": "4–7 %", "CVR Meta": "3–6 %",  "CPC Google (S/)": "1.00–2.00", "Ticket típico (S/)": "8 000–20 000","Tasa cierre": "5–10 %",  "ROAS objetivo": "≥ 5×"},
    {"Sector":          "Eventos",     "CTR Google": "4–6 %",  "CTR Meta": "1.5–3 %", "CTR TikTok": "2–4 %",  "CVR Google": "3–5 %",  "CVR Meta": "4–7 %",  "CPC Google (S/)": "0.60–1.20", "Ticket típico (S/)": "80–500",    "Tasa cierre": "60–80 %", "ROAS objetivo": "≥ 4×"},
    {"Sector": "Salud / Clínicas",     "CTR Google": "3–5 %",  "CTR Meta": "0.8–1.5 %","CTR TikTok": "0.5–1 %","CVR Google": "5–8 %", "CVR Meta": "3–5 %",  "CPC Google (S/)": "1.50–3.50", "Ticket típico (S/)": "80–200",    "Tasa cierre": "30–50 %", "ROAS objetivo": "≥ 2×"},
])


# =====================================================
# VALIDACIÓN
# =====================================================

def validar_columnas(df, columnas, nombre_hoja):
    faltantes = [c for c in columnas if c not in df.columns]
    if faltantes:
        st.error(f"Faltan columnas en la hoja {nombre_hoja}: {faltantes}")
        return False
    return True


# =====================================================
# RUIDO Y FACTORES DE MERCADO
# =====================================================

def ruido_lognormal(valor, variacion):
    """
    Log-normal: siempre positivo y con cola derecha más larga que la gaussiana,
    lo que reproduce mejor los picos de demanda reales (eventos, virales, etc.).
    """
    if variacion <= 0:
        return max(valor, 0.0001)
    sigma = np.sqrt(np.log(1 + variacion ** 2))
    return max(valor * np.random.lognormal(0, sigma), 0.0001)


def factor_aprendizaje(dia, plataforma):
    """
    Las plataformas optimizan la entrega al acumular datos de conversión.
    El rendimiento comienza al 60 % y alcanza el 100 % al final del aprendizaje.
    """
    n = LEARNING_DAYS.get(plataforma, 7)
    if dia <= n:
        return 0.60 + 0.40 * (dia / n)
    return 1.0


def factor_fatiga_creativa(dia, dias_total, plataforma):
    """
    Audiencia que ya vio el anuncio múltiples veces responde menos (banner blindness).
    El efecto es más pronunciado en Meta y TikTok, donde el feed es muy repetitivo.
    """
    tasa = FATIGA_MAX.get(plataforma, 0.20)
    return max(1.0 - tasa * (dia / dias_total), 1.0 - tasa)


def subastas_del_dia(subastas_base, dia):
    dow = (dia - 1) % 7
    return max(1, int(subastas_base * DOW_TRAFFIC[dow]))


# =====================================================
# SCORES DE PLATAFORMA
# =====================================================

def score_google(puja, quality_score):
    return puja * quality_score


def score_meta(puja, ctr, cvr, calidad_creativa, fuerza_marca):
    return puja * ctr * cvr * calidad_creativa * fuerza_marca


def score_tiktok(puja, ctr, engagement, calidad_creativa, fuerza_marca):
    return puja * ctr * engagement * calidad_creativa * fuerza_marca


def calcular_score(plataforma, puja, quality_score, ctr, cvr,
                   calidad_creativa, engagement, fuerza_marca):
    if plataforma == "Google Ads":
        return score_google(puja, quality_score)
    elif plataforma == "Meta Ads":
        return score_meta(puja, ctr, cvr, calidad_creativa, fuerza_marca)
    elif plataforma == "TikTok Ads":
        return score_tiktok(puja, ctr, engagement, calidad_creativa, fuerza_marca)
    return puja


# =====================================================
# BID ADJUSTMENT AUTOMÁTICO (Target CPA)
# =====================================================

def ajuste_puja_automatico(puja_base, historial_cpa, ticket_promedio, objetivo):
    """
    Replica el comportamiento de las estrategias de puja automáticas (Target CPA).
    Si el CPA reciente está por encima del objetivo, la puja baja; si está por debajo, sube.
    El cambio máximo por día es ±40 % de la puja base.
    """
    if objetivo != "conversión" or len(historial_cpa) < 3:
        return puja_base
    cpa_reciente = np.mean(historial_cpa[-5:])
    if cpa_reciente <= 0:
        return puja_base
    cpa_target = ticket_promedio * 0.33
    ratio = cpa_target / cpa_reciente
    factor = min(max(ratio, 0.60), 1.40)
    return puja_base * factor


# =====================================================
# SIMULACIÓN PRINCIPAL
# =====================================================

def simular(df_plan, df_competidores, df_mercado):
    registros = []

    for _, camp in df_plan.iterrows():
        plataforma   = camp["plataforma"]
        mercado      = df_mercado[df_mercado["plataforma"] == plataforma].iloc[0]
        competidores = df_competidores[df_competidores["plataforma"] == plataforma].copy()

        presupuesto_total    = float(camp["presupuesto"])
        dias                 = int(camp["dias"])
        presupuesto_diario   = presupuesto_total / dias
        presupuesto_restante = presupuesto_total

        subastas_base  = int(mercado["subastas_diarias"])
        ruido_mercado  = float(mercado["ruido"])
        objetivo       = camp["objetivo"]
        cpc_promedio   = float(mercado["cpc_promedio"])

        # Presupuesto diario por competidor para agotamiento
        comp_budget_dia = {
            comp["competidor"]: float(comp["presupuesto_estimado"]) / dias
            for _, comp in competidores.iterrows()
        }

        historial_cpa = []
        puja_ajustada = float(camp["puja_base"])

        for dia in range(1, dias + 1):
            n_subastas = subastas_del_dia(subastas_base, dia)
            f_aprend   = factor_aprendizaje(dia, plataforma)
            f_fatiga   = factor_fatiga_creativa(dia, dias, plataforma)

            puja_ajustada = ajuste_puja_automatico(
                float(camp["puja_base"]), historial_cpa,
                float(camp["ticket_promedio"]), objetivo
            )

            comp_gasto_dia = {c: 0.0 for c in comp_budget_dia}
            gasto_diario   = 0.0
            ventas_dia     = 0
            gasto_dia_acum = 0.0

            for subasta in range(1, n_subastas + 1):
                if presupuesto_restante <= 0:
                    break
                if gasto_diario >= presupuesto_diario:
                    break

                participantes = []

                # — Alumno —
                puja_alumno  = ruido_lognormal(puja_ajustada, ruido_mercado)
                ctr_efectivo = float(camp["ctr_esperado"]) * f_fatiga * f_aprend

                score_a = calcular_score(
                    plataforma     = plataforma,
                    puja           = puja_alumno,
                    quality_score  = float(camp["quality_score"]),
                    ctr            = ctr_efectivo,
                    cvr            = float(camp["cvr_esperado"]),
                    calidad_creativa = float(camp["calidad_creativa"]),
                    engagement     = float(camp["engagement"]),
                    fuerza_marca   = 1.0
                )

                participantes.append({
                    "nombre": camp["marca"],
                    "tipo":   "Alumno",
                    "puja":   puja_alumno,
                    "score":  score_a,
                    "quality_score": float(camp["quality_score"]),
                    "ctr":   ctr_efectivo,
                    "cvr":   float(camp["cvr_esperado"]),
                    "engagement": float(camp["engagement"]),
                    "ticket":      float(camp["ticket_promedio"]),
                    "tasa_cierre": float(camp["tasa_cierre"])
                })

                # — Competidores —
                for _, comp in competidores.iterrows():
                    nombre_c = comp["competidor"]

                    # Competidor agotó su presupuesto diario → sale del mercado
                    if comp_gasto_dia[nombre_c] >= comp_budget_dia[nombre_c]:
                        continue

                    # No todos pujan en cada subasta
                    if np.random.random() > PROB_PARTICIPACION_COMP:
                        continue

                    puja_c  = ruido_lognormal(float(comp["puja_base"]), ruido_mercado)
                    score_c = calcular_score(
                        plataforma     = plataforma,
                        puja           = puja_c,
                        quality_score  = float(comp["quality_score"]),
                        ctr            = float(comp["ctr_estimado"]),
                        cvr            = float(comp["cvr_estimado"]),
                        calidad_creativa = float(comp["calidad_creativa"]),
                        engagement     = float(comp["engagement"]),
                        fuerza_marca   = float(comp["fuerza_marca"])
                    )
                    participantes.append({
                        "nombre": nombre_c,
                        "tipo":   "Competidor",
                        "puja":   puja_c,
                        "score":  score_c,
                        "quality_score": float(comp["quality_score"]),
                        "ctr":   float(comp["ctr_estimado"]),
                        "cvr":   float(comp["cvr_estimado"]),
                        "engagement": float(comp["engagement"]),
                        "ticket":      0,
                        "tasa_cierre": 0
                    })

                # Garantizar al menos un competidor de mercado (piso de mercado)
                if len(participantes) < 2:
                    puja_piso  = ruido_lognormal(cpc_promedio, ruido_mercado)
                    score_piso = ruido_lognormal(cpc_promedio * 5, ruido_mercado)
                    participantes.append({
                        "nombre": "_mercado", "tipo": "Mercado",
                        "puja": puja_piso, "score": score_piso,
                        "quality_score": 5, "ctr": 0.02, "cvr": 0.02,
                        "engagement": 1.0, "ticket": 0, "tasa_cierre": 0
                    })

                participantes = sorted(participantes, key=lambda x: x["score"], reverse=True)
                ganador  = participantes[0]
                segundo  = participantes[1]
                n_comp_activos = sum(1 for p in participantes if p["tipo"] != "Alumno")

                gano_alumno = ganador["tipo"] == "Alumno"
                impresiones = clics = leads = ventas = ingresos = gasto = 0

                if gano_alumno:
                    # Segunda subasta: el precio es el score del segundo / calidad del ganador
                    if plataforma == "Google Ads":
                        gasto_raw = (segundo["score"] / max(ganador["quality_score"], 0.01))
                    else:
                        gasto_raw = segundo["puja"] * np.random.uniform(0.92, 1.05)

                    gasto = min(gasto_raw, puja_alumno)  # nunca más que tu puja máxima
                    gasto = min(gasto, presupuesto_restante, presupuesto_diario - gasto_diario)
                    gasto = max(gasto, 0.0)

                    impresiones = 1
                    clics  = np.random.binomial(1, min(ganador["ctr"], 1.0))
                    leads  = np.random.binomial(clics,  min(ganador["cvr"], 1.0)) if clics  else 0
                    ventas = np.random.binomial(leads,  min(ganador["tasa_cierre"], 1.0)) if leads else 0
                    ingresos = ventas * ganador["ticket"]

                    presupuesto_restante -= gasto
                    gasto_diario         += gasto
                    ventas_dia           += ventas
                    gasto_dia_acum       += gasto

                else:
                    # Competidor ganó: descontar de su presupuesto diario
                    if ganador["tipo"] == "Competidor":
                        comp_gasto_dia[ganador["nombre"]] += ganador["puja"] * 0.75

                registros.append({
                    "dia":              dia,
                    "dia_semana":       DOW_LABELS[(dia - 1) % 7],
                    "plataforma":       plataforma,
                    "campaña":          camp["campaña"],
                    "subasta_id":       f"{plataforma}_{dia}_{subasta}",
                    "ganador":          ganador["nombre"],
                    "gano_alumno":      gano_alumno,
                    "puja_alumno":      round(puja_alumno, 4),
                    "puja_ajustada":    round(puja_ajustada, 4),
                    "score_alumno":     round(score_a, 6),
                    "score_ganador":    round(ganador["score"], 6),
                    "n_competidores":   n_comp_activos,
                    "factor_aprendizaje": round(f_aprend, 3),
                    "factor_fatiga":    round(f_fatiga, 3),
                    "impresiones":      impresiones,
                    "clics":            clics,
                    "leads":            leads,
                    "ventas":           ventas,
                    "gasto":            gasto,
                    "ingresos":         ingresos
                })

            # CPA del día para el bid adjustment del día siguiente
            if ventas_dia > 0 and gasto_dia_acum > 0:
                historial_cpa.append(gasto_dia_acum / ventas_dia)

    return pd.DataFrame(registros)


# =====================================================
# RESÚMENES
# =====================================================

def resumen_resultados(df):
    resumen = df.groupby(["plataforma", "campaña"]).agg(
        subastas         = ("subasta_id",   "count"),
        subastas_ganadas = ("gano_alumno",  "sum"),
        impresiones      = ("impresiones",  "sum"),
        clics            = ("clics",        "sum"),
        leads            = ("leads",        "sum"),
        ventas           = ("ventas",       "sum"),
        gasto            = ("gasto",        "sum"),
        ingresos         = ("ingresos",     "sum")
    ).reset_index()

    resumen["win_rate"] = resumen["subastas_ganadas"] / resumen["subastas"]
    resumen["ctr_real"] = resumen["clics"]  / resumen["impresiones"].replace(0, np.nan)
    resumen["cvr_real"] = resumen["leads"]  / resumen["clics"].replace(0, np.nan)
    resumen["cpc_real"] = resumen["gasto"]  / resumen["clics"].replace(0, np.nan)
    resumen["cpm_real"] = resumen["gasto"]  / resumen["impresiones"].replace(0, np.nan) * 1000
    resumen["cpl_real"] = resumen["gasto"]  / resumen["leads"].replace(0, np.nan)
    resumen["cpa_real"] = resumen["gasto"]  / resumen["ventas"].replace(0, np.nan)
    resumen["roas"]     = resumen["ingresos"] / resumen["gasto"].replace(0, np.nan)

    return resumen.fillna(0)


def resumen_diario(df_sim):
    diario = df_sim.groupby(["dia", "dia_semana"]).agg(
        gasto              = ("gasto",              "sum"),
        impresiones        = ("impresiones",        "sum"),
        clics              = ("clics",              "sum"),
        leads              = ("leads",              "sum"),
        ventas             = ("ventas",             "sum"),
        subastas_ganadas   = ("gano_alumno",        "sum"),
        subastas           = ("subasta_id",         "count"),
        puja_ajustada      = ("puja_ajustada",      "mean"),
        factor_aprendizaje = ("factor_aprendizaje", "mean"),
        factor_fatiga      = ("factor_fatiga",      "mean"),
        n_competidores     = ("n_competidores",     "mean")
    ).reset_index()

    diario["win_rate"]       = diario["subastas_ganadas"] / diario["subastas"]
    diario["gasto_acumulado"] = diario["gasto"].cumsum()
    return diario


# =====================================================
# LABORATORIO DE PUJAS — subasta individual
# =====================================================

def simular_subasta_unica(plataforma, puja_val, quality_score_a, ctr_a, cvr_a,
                           calidad_creativa_a, engagement_a, marca_alumno,
                           competidores_df, ruido_mercado):
    participantes = []

    puja_a  = ruido_lognormal(puja_val, ruido_mercado)
    score_a = calcular_score(plataforma, puja_a, quality_score_a, ctr_a, cvr_a,
                             calidad_creativa_a, engagement_a, 1.0)
    participantes.append({
        "Participante": marca_alumno + " ★",
        "Tipo":  "Tu marca",
        "Puja":  round(puja_a,  4),
        "Score": round(score_a, 6)
    })

    for _, comp in competidores_df.iterrows():
        if np.random.random() > PROB_PARTICIPACION_COMP:
            continue
        puja_c  = ruido_lognormal(float(comp["puja_base"]), ruido_mercado)
        score_c = calcular_score(plataforma, puja_c,
                                 float(comp["quality_score"]),
                                 float(comp["ctr_estimado"]),
                                 float(comp["cvr_estimado"]),
                                 float(comp["calidad_creativa"]),
                                 float(comp["engagement"]),
                                 float(comp["fuerza_marca"]))
        participantes.append({
            "Participante": comp["competidor"],
            "Tipo":  "Competidor",
            "Puja":  round(puja_c,  4),
            "Score": round(score_c, 6)
        })

    if len(participantes) < 2:
        participantes.append({
            "Participante": "_mercado", "Tipo": "Mercado",
            "Puja": round(puja_val * 0.5, 4),
            "Score": round(puja_val * 2, 6)
        })

    return sorted(participantes, key=lambda x: x["Score"], reverse=True)


# =====================================================
# ANÁLISIS DE SENSIBILIDAD
# =====================================================

def analizar_sensibilidad_puja(camp_row, df_competidores, df_mercado):
    multiplicadores = [0.5, 0.7, 0.85, 1.0, 1.2, 1.5, 2.0]
    resultados = []
    puja_original = float(camp_row["puja_base"])

    for mult in multiplicadores:
        camp_mod = camp_row.copy()
        camp_mod["puja_base"] = puja_original * mult
        df_sim_s  = simular(pd.DataFrame([camp_mod]), df_competidores, df_mercado)
        df_res_s  = resumen_resultados(df_sim_s)

        if len(df_res_s) > 0:
            row = df_res_s.iloc[0]
            resultados.append({
                "Multiplicador": f"{mult:.2f}x",
                "Puja":       round(puja_original * mult, 4),
                "Win Rate":   round(row["win_rate"],  3),
                "CPC Real":   round(row["cpc_real"],  4),
                "Impresiones": int(row["impresiones"]),
                "Clics":       int(row["clics"]),
                "Leads":       int(row["leads"]),
                "ROAS":        round(row["roas"], 2)
            })

    return pd.DataFrame(resultados)


# =====================================================
# HELPERS DE VISUALIZACIÓN
# =====================================================

COLORES = {
    "alumno":      "#2196F3",
    "competidor":  "#9E9E9E",
    "ok":          "#4CAF50",
    "warning":     "#FF9800",
    "bad":         "#F44336",
    "reference":   "#78909C",
    "accent":      "#7B1FA2",
}


def semaforo(valor, umbrales_ok, umbrales_warn):
    """Devuelve 🟢 / 🟡 / 🔴 según umbrales (mayor = mejor)."""
    if valor >= umbrales_ok:
        return "🟢"
    if valor >= umbrales_warn:
        return "🟡"
    return "🔴"


def guia(texto_corto, texto_largo=None):
    """Muestra una pista corta y un expander opcional con más detalle."""
    st.caption(f"📌 {texto_corto}")
    if texto_largo:
        with st.expander("¿Cómo interpretar este gráfico?"):
            st.markdown(texto_largo)


def fig_base(titulo, alto=350):
    fig = go.Figure()
    fig.update_layout(
        title=dict(text=titulo, font=dict(size=15)),
        height=alto,
        margin=dict(t=45, b=35, l=10, r=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        plot_bgcolor="white",
        paper_bgcolor="white",
    )
    fig.update_xaxes(showgrid=True, gridcolor="#EEEEEE")
    fig.update_yaxes(showgrid=True, gridcolor="#EEEEEE")
    return fig


def añadir_linea_referencia(fig, y, texto, color=None, dash="dash"):
    color = color or COLORES["reference"]
    fig.add_hline(
        y=y, line_dash=dash, line_color=color, line_width=1.5,
        annotation_text=f"  {texto}",
        annotation_font_color=color,
        annotation_position="bottom right"
    )


def añadir_zona_vertical(fig, x0, x1, texto, color="rgba(33,150,243,0.08)"):
    fig.add_vrect(
        x0=x0, x1=x1, fillcolor=color, line_width=0,
        annotation_text=texto, annotation_position="top left",
        annotation_font_size=11, annotation_font_color="#555"
    )


def estilo_tabla_resumen(df):
    """Aplica colores semáforo a las columnas clave del resumen."""
    styled = df.style.format({
        "win_rate": "{:.1%}", "ctr_real": "{:.2%}", "cvr_real": "{:.2%}",
        "cpc_real": "S/ {:.3f}", "cpm_real": "S/ {:.2f}",
        "cpl_real": "S/ {:.2f}", "cpa_real": "S/ {:.2f}",
        "roas": "{:.2f}", "gasto": "S/ {:.2f}", "ingresos": "S/ {:.2f}",
    }, na_rep="—")

    def color_win_rate(val):
        if val >= 0.50: return "background-color:#C8E6C9; color:#1B5E20"
        if val >= 0.25: return "background-color:#FFF9C4; color:#F57F17"
        return "background-color:#FFCDD2; color:#B71C1C"

    def color_roas(val):
        if val >= 3:   return "background-color:#C8E6C9; color:#1B5E20"
        if val >= 1:   return "background-color:#FFF9C4; color:#F57F17"
        return "background-color:#FFCDD2; color:#B71C1C"

    styled = styled.map(color_win_rate, subset=["win_rate"])
    styled = styled.map(color_roas,     subset=["roas"])
    return styled


# =====================================================
# EXPORT A EXCEL
# =====================================================

def exportar_excel(df_plan, df_competidores, df_mercado):
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df_plan.to_excel(writer,         sheet_name="plan",         index=False)
        df_competidores.to_excel(writer, sheet_name="competidores", index=False)
        df_mercado.to_excel(writer,      sheet_name="mercado",      index=False)
    return buf.getvalue()


# =====================================================
# APP
# =====================================================

# — Inicializar session state con datos por defecto —
if "df_plan" not in st.session_state:
    st.session_state.df_plan         = DEFAULT_PLAN.copy()
    st.session_state.df_competidores = DEFAULT_COMPETIDORES.copy()
    st.session_state.df_mercado      = DEFAULT_MERCADO.copy()
    st.session_state.df_sim          = None
    st.session_state.df_resumen      = None

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "⚙️ Datos y Configuración",
    "🎯 Laboratorio de Pujas",
    "🚀 Simulación Completa",
    "📈 Análisis de Sensibilidad",
    "🔬 Dinámica de Campaña"
])

# Alias locales — siempre apuntan a la versión actual en session state
df_plan         = st.session_state.df_plan
df_competidores = st.session_state.df_competidores
df_mercado      = st.session_state.df_mercado

# ── TAB 1: Datos y Configuración ──────────────────────────────────────────
with tab1:
    st.markdown(
        "Edita los parámetros directamente en las tablas o carga tu propio Excel. "
        "La simulación usará siempre los datos que ves aquí."
    )

    # — Importar / Exportar —
    col_imp, col_exp, col_rst = st.columns([2, 2, 1])

    with col_imp:
        uploaded_file = st.file_uploader(
            "📥 Importar Excel (reemplaza datos actuales)", type=["xlsx"],
            help="El archivo debe tener tres hojas: plan, competidores y mercado."
        )
        if uploaded_file:
            columnas_plan    = ["marca","plataforma","campaña","objetivo","presupuesto","dias","puja_base","ctr_esperado","cvr_esperado","tasa_cierre","ticket_promedio","quality_score","calidad_creativa","engagement"]
            columnas_comp    = ["competidor","plataforma","puja_base","presupuesto_estimado","quality_score","calidad_creativa","engagement","ctr_estimado","cvr_estimado","fuerza_marca"]
            columnas_mercado = ["plataforma","subastas_diarias","cpc_promedio","cpm_promedio","ctr_promedio","cvr_promedio","nivel_competencia","ruido"]
            try:
                tmp_plan = pd.read_excel(uploaded_file, sheet_name="plan")
                tmp_comp = pd.read_excel(uploaded_file, sheet_name="competidores")
                tmp_mkt  = pd.read_excel(uploaded_file, sheet_name="mercado")
                valido = (
                    validar_columnas(tmp_plan, columnas_plan,    "plan") and
                    validar_columnas(tmp_comp, columnas_comp,    "competidores") and
                    validar_columnas(tmp_mkt,  columnas_mercado, "mercado")
                )
                if valido:
                    st.session_state.df_plan         = tmp_plan
                    st.session_state.df_competidores = tmp_comp
                    st.session_state.df_mercado      = tmp_mkt
                    st.session_state.df_sim          = None
                    st.session_state.df_resumen      = None
                    df_plan         = st.session_state.df_plan
                    df_competidores = st.session_state.df_competidores
                    df_mercado      = st.session_state.df_mercado
                    st.success("Excel importado correctamente.")
            except Exception as e:
                st.error(f"Error al leer el Excel: {e}")

    with col_exp:
        st.markdown("**📤 Exportar configuración actual**")
        excel_bytes = exportar_excel(df_plan, df_competidores, df_mercado)
        st.download_button(
            label="Descargar Excel",
            data=excel_bytes,
            file_name="presupuesto_simulacion.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            help="Descarga las tres hojas con los datos actuales para guardar tu configuración."
        )

    with col_rst:
        st.markdown("**🔄 Resetear**")
        if st.button("Valores por defecto", help="Restaura los parámetros originales del simulador."):
            st.session_state.df_plan         = DEFAULT_PLAN.copy()
            st.session_state.df_competidores = DEFAULT_COMPETIDORES.copy()
            st.session_state.df_mercado      = DEFAULT_MERCADO.copy()
            st.session_state.df_sim          = None
            st.session_state.df_resumen      = None
            st.rerun()

    st.divider()

    # ── Selector de caso de ejemplo ──
    st.subheader("Casos de ejemplo")
    st.markdown(
        "Elige un caso preconfigurado con datos reales de mercado peruano. "
        "Puedes modificarlo después en las tablas de abajo."
    )

    nombres_casos = ["— Usar mis propios datos —"] + list(CASOS.keys())
    caso_sel = st.selectbox("Sector / Caso:", nombres_casos, key="sel_caso")

    if caso_sel != "— Usar mis propios datos —":
        caso = CASOS[caso_sel]
        col_desc, col_btn = st.columns([4, 1])
        with col_desc:
            st.info(f"**{caso_sel}** — {caso['descripcion']}")
        with col_btn:
            if st.button("Cargar caso", key="btn_cargar_caso", type="primary"):
                st.session_state.df_plan         = caso["plan"].copy()
                st.session_state.df_competidores = caso["competidores"].copy()
                st.session_state.df_mercado      = caso["mercado"].copy()
                st.session_state.df_sim          = None
                st.session_state.df_resumen      = None
                st.rerun()

    # ── Benchmarks de referencia ──
    with st.expander("📊 Benchmarks de referencia por sector — ¿mis números son razonables?"):
        st.markdown(
            "Usa esta tabla para verificar que los parámetros de tu plan están dentro de rangos reales. "
            "Si un valor está muy lejos del benchmark, revísalo antes de simular."
        )
        st.dataframe(BENCHMARKS.set_index("Sector"), use_container_width=True)
        st.caption(
            "Fuentes de referencia: WordStream Industry Benchmarks 2024, Meta Business Insights LatAm, "
            "Google Ads Benchmarks Peru 2024. Los rangos son aproximados y varían según temporada y segmentación."
        )

    st.divider()

    # ── Plan de medios ──
    st.subheader("Plan de medios")
    st.caption("Agrega, elimina o edita campañas. Cada fila es una campaña.")
    PLATAFORMAS = ["Google Ads", "Meta Ads", "TikTok Ads"]
    OBJETIVOS   = ["conversión", "tráfico", "alcance", "leads"]

    edited_plan = st.data_editor(
        st.session_state.df_plan,
        num_rows="dynamic",
        use_container_width=True,
        key="editor_plan",
        column_config={
            "marca":            st.column_config.TextColumn("Marca", help="Nombre de tu marca"),
            "plataforma":       st.column_config.SelectboxColumn("Plataforma", options=PLATAFORMAS, required=True),
            "campaña":          st.column_config.TextColumn("Campaña"),
            "objetivo":         st.column_config.SelectboxColumn("Objetivo", options=OBJETIVOS, required=True),
            "presupuesto":      st.column_config.NumberColumn("Presupuesto (S/)", min_value=100, step=100, format="S/ %.0f"),
            "dias":             st.column_config.NumberColumn("Días", min_value=7, max_value=90, step=1),
            "puja_base":        st.column_config.NumberColumn("Puja Base (S/)", min_value=0.01, step=0.01, format="S/ %.3f",
                                    help="Puja máxima que estás dispuesto a pagar por clic/impresión"),
            "ctr_esperado":     st.column_config.NumberColumn("CTR Esperado", min_value=0.001, max_value=0.5, step=0.001, format="%.3f",
                                    help="Proporción de impresiones que generan clic (0–1). Google Search: ~0.03; Display/Meta: ~0.01"),
            "cvr_esperado":     st.column_config.NumberColumn("CVR Esperado", min_value=0.001, max_value=1.0, step=0.001, format="%.3f",
                                    help="Proporción de clics que generan lead (0–1)"),
            "tasa_cierre":      st.column_config.NumberColumn("Tasa Cierre", min_value=0.01, max_value=1.0, step=0.01, format="%.2f",
                                    help="Proporción de leads que se convierten en venta (0–1)"),
            "ticket_promedio":  st.column_config.NumberColumn("Ticket (S/)", min_value=1, step=10, format="S/ %.0f"),
            "quality_score":    st.column_config.NumberColumn("Quality Score", min_value=1.0, max_value=10.0, step=0.5,
                                    help="Google: 1–10 según relevancia de palabra, anuncio y landing. Meta/TikTok: usa escala 1–10 como proxy de calidad."),
            "calidad_creativa": st.column_config.NumberColumn("Calidad Creativa", min_value=0.1, max_value=2.0, step=0.1,
                                    help="Multiplicador 0.1–2.0. 1.0 = promedio; >1 = creatividad superior al mercado"),
            "engagement":       st.column_config.NumberColumn("Engagement", min_value=0.1, max_value=2.0, step=0.1,
                                    help="Multiplicador de engagement histórico de tu cuenta en la plataforma"),
        }
    )
    if not edited_plan.equals(st.session_state.df_plan):
        st.session_state.df_plan = edited_plan
        st.session_state.df_sim  = None
        df_plan = edited_plan

    # ── Competidores ──
    st.subheader("Competidores")
    st.caption("Define los rivales que participan en las subastas de cada plataforma.")
    edited_comp = st.data_editor(
        st.session_state.df_competidores,
        num_rows="dynamic",
        use_container_width=True,
        key="editor_comp",
        column_config={
            "competidor":          st.column_config.TextColumn("Competidor"),
            "plataforma":          st.column_config.SelectboxColumn("Plataforma", options=PLATAFORMAS, required=True),
            "puja_base":           st.column_config.NumberColumn("Puja Base (S/)", min_value=0.01, step=0.01, format="S/ %.3f"),
            "presupuesto_estimado":st.column_config.NumberColumn("Presupuesto Est. (S/)", min_value=100, step=100, format="S/ %.0f",
                                       help="Presupuesto diario estimado del rival. Al agotarse, sale del mercado ese día."),
            "quality_score":       st.column_config.NumberColumn("Quality Score", min_value=1.0, max_value=10.0, step=0.5),
            "calidad_creativa":    st.column_config.NumberColumn("Cal. Creativa", min_value=0.1, max_value=2.0, step=0.1),
            "engagement":          st.column_config.NumberColumn("Engagement", min_value=0.1, max_value=2.0, step=0.1),
            "ctr_estimado":        st.column_config.NumberColumn("CTR Est.", min_value=0.001, max_value=0.5, step=0.001, format="%.3f"),
            "cvr_estimado":        st.column_config.NumberColumn("CVR Est.", min_value=0.001, max_value=1.0, step=0.001, format="%.3f"),
            "fuerza_marca":        st.column_config.NumberColumn("Fuerza Marca", min_value=0.1, max_value=2.0, step=0.1,
                                       help="Multiplicador de reconocimiento de marca. 1.0 = neutro; >1 = marca reconocida"),
        }
    )
    if not edited_comp.equals(st.session_state.df_competidores):
        st.session_state.df_competidores = edited_comp
        st.session_state.df_sim          = None
        df_competidores = edited_comp

    # ── Mercado ──
    st.subheader("Parámetros de mercado")
    st.caption("Una fila por plataforma. Estos valores reflejan las condiciones generales del mercado.")
    edited_mkt = st.data_editor(
        st.session_state.df_mercado,
        num_rows="fixed",
        use_container_width=True,
        key="editor_mkt",
        column_config={
            "plataforma":        st.column_config.SelectboxColumn("Plataforma", options=PLATAFORMAS, required=True),
            "subastas_diarias":  st.column_config.NumberColumn("Subastas/Día", min_value=10, max_value=5000, step=10,
                                     help="Número de subastas simuladas por día. Más subastas = simulación más detallada pero más lenta."),
            "cpc_promedio":      st.column_config.NumberColumn("CPC Mercado (S/)", min_value=0.01, step=0.01, format="S/ %.2f"),
            "cpm_promedio":      st.column_config.NumberColumn("CPM Mercado (S/)", min_value=0.1, step=0.1, format="S/ %.1f"),
            "ctr_promedio":      st.column_config.NumberColumn("CTR Mercado", min_value=0.001, max_value=0.5, step=0.001, format="%.3f"),
            "cvr_promedio":      st.column_config.NumberColumn("CVR Mercado", min_value=0.001, max_value=0.5, step=0.001, format="%.3f"),
            "nivel_competencia": st.column_config.SelectboxColumn("Competencia", options=["bajo", "medio", "alto", "muy alto"]),
            "ruido":             st.column_config.NumberColumn("Ruido (σ)", min_value=0.01, max_value=0.5, step=0.01, format="%.2f",
                                     help="Desviación estándar del ruido log-normal. Mayor σ = subastas más impredecibles. "
                                          "Valores típicos: 0.10 (mercado estable) a 0.30 (mercado volátil)."),
        }
    )
    if not edited_mkt.equals(st.session_state.df_mercado):
        st.session_state.df_mercado = edited_mkt
        st.session_state.df_sim     = None
        df_mercado = edited_mkt

    if st.session_state.df_sim is None:
        st.info("Los datos han cambiado. Ve a **🚀 Simulación Completa** para ejecutar con los nuevos parámetros.")

        # ── TAB 2: Laboratorio de Pujas ───────────────────────────────────────
        with tab2:
            st.subheader("Laboratorio de Pujas")
            st.markdown(
                "Ajusta los parámetros y simula subastas individuales en tiempo real. "
                "El ruido es log-normal y la participación de competidores es variable (≈82 %)."
            )

            camp_sel      = st.selectbox("Campaña", df_plan["campaña"].tolist(), key="sel_lab")
            camp_row      = df_plan[df_plan["campaña"] == camp_sel].iloc[0]
            plataforma_sel = camp_row["plataforma"]
            mercado_row   = df_mercado[df_mercado["plataforma"] == plataforma_sel].iloc[0]
            competidores_sel = df_competidores[df_competidores["plataforma"] == plataforma_sel]
            ruido_m       = float(mercado_row["ruido"])

            st.caption(
                f"Plataforma: **{plataforma_sel}** — "
                f"Competidores en esta plataforma: **{len(competidores_sel)}** — "
                f"Ruido de mercado: **{ruido_m}**"
            )

            col_a, col_b, col_c = st.columns(3)
            with col_a:
                puja_adj = st.slider(
                    "Puja base",
                    min_value=round(float(camp_row["puja_base"]) * 0.3, 4),
                    max_value=round(float(camp_row["puja_base"]) * 3.0, 4),
                    value=float(camp_row["puja_base"]),
                    step=round(float(camp_row["puja_base"]) * 0.05, 4),
                    format="%.4f"
                )
            with col_b:
                qs_adj = st.slider(
                    "Quality Score / Calidad",
                    min_value=1.0, max_value=10.0,
                    value=float(camp_row["quality_score"]),
                    step=0.5
                )
            with col_c:
                n_sims = st.slider("Número de subastas a simular", 10, 500, 100)

            if st.button("▶ Simular subastas", key="btn_lab"):
                wins, posiciones = 0, []
                ultimo_ranking = None

                for _ in range(n_sims):
                    ranking = simular_subasta_unica(
                        plataforma       = plataforma_sel,
                        puja_val         = puja_adj,
                        quality_score_a  = qs_adj,
                        ctr_a            = float(camp_row["ctr_esperado"]),
                        cvr_a            = float(camp_row["cvr_esperado"]),
                        calidad_creativa_a = float(camp_row["calidad_creativa"]),
                        engagement_a     = float(camp_row["engagement"]),
                        marca_alumno     = camp_row["marca"],
                        competidores_df  = competidores_sel,
                        ruido_mercado    = ruido_m
                    )
                    gano = ranking[0]["Tipo"] == "Tu marca"
                    pos  = next(i + 1 for i, p in enumerate(ranking) if p["Tipo"] == "Tu marca")
                    if gano:
                        wins += 1
                    posiciones.append(pos)
                    ultimo_ranking = ranking

                win_pct = wins / n_sims
                avg_pos = np.mean(posiciones)

                col_m1, col_m2, col_m3 = st.columns(3)
                col_m1.metric("Subastas ganadas",  f"{wins} / {n_sims}")
                col_m2.metric("Win Rate",           f"{win_pct:.1%}")
                col_m3.metric("Posición promedio",  f"{avg_pos:.1f}")

                st.markdown("#### Detalle de la última subasta simulada")
                df_ranking = pd.DataFrame(ultimo_ranking)
                df_ranking.insert(0, "Pos", range(1, len(df_ranking) + 1))

                def highlight_alumno(row):
                    if row["Tipo"] == "Tu marca":
                        return ["background-color: #d4edda; font-weight: bold"] * len(row)
                    return [""] * len(row)

                st.dataframe(
                    df_ranking.style.apply(highlight_alumno, axis=1),
                    use_container_width=True, hide_index=True
                )

                st.markdown("#### Score por participante (última subasta)")
                guia(
                    "Tu score debe superar al del rival más cercano. Si la diferencia es pequeña, "
                    "cualquier fluctuación de mercado puede hacerte perder.",
                    "**Score** = puja × factores de calidad. En Google es puja × Quality Score; "
                    "en Meta y TikTok también influyen CTR, CVR y creatividad.\n\n"
                    "- Barra **azul** = tu marca.\n"
                    "- Barra **gris** = competidores.\n"
                    "- Si tu barra no es la más alta, perdiste esa subasta."
                )
                colores_bar = [
                    COLORES["alumno"] if r["Tipo"] == "Tu marca" else COLORES["competidor"]
                    for r in ultimo_ranking
                ]
                fig_score = fig_base("Score por participante")
                fig_score.add_trace(go.Bar(
                    x=df_ranking["Participante"],
                    y=df_ranking["Score"],
                    marker_color=colores_bar,
                    text=df_ranking["Score"].apply(lambda v: f"{v:.4f}"),
                    textposition="outside"
                ))
                fig_score.update_layout(showlegend=False, yaxis_title="Ad Score")
                st.plotly_chart(fig_score, use_container_width=True)

                st.markdown("#### Distribución de posiciones obtenidas")
                guia(
                    f"Ganaste {wins} de {n_sims} subastas ({win_pct:.0%}). "
                    "Idealmente más del 40 % deben ser posición 1.",
                    "Cada barra muestra cuántas veces terminaste en esa posición.\n\n"
                    "- **Posición 1** = ganaste, el anuncio se muestra y pagas segunda subasta.\n"
                    "- **Posición 2 o más** = perdiste, no hay impresión ni gasto.\n\n"
                    "Una distribución concentrada en posición 1 indica consistencia. "
                    "Si está repartida en varias posiciones, el mercado es volátil o tu puja es límite."
                )
                pos_series = pd.Series(posiciones)
                pos_counts = pos_series.value_counts().sort_index()
                colores_pos = [
                    COLORES["ok"] if p == 1 else (COLORES["warning"] if p == 2 else COLORES["bad"])
                    for p in pos_counts.index
                ]
                fig_pos = fig_base("¿En qué posición terminaste?")
                fig_pos.add_trace(go.Bar(
                    x=[f"Pos. {p}" for p in pos_counts.index],
                    y=pos_counts.values,
                    marker_color=colores_pos,
                    text=pos_counts.values,
                    textposition="outside"
                ))
                fig_pos.update_layout(showlegend=False, yaxis_title="Frecuencia")
                st.plotly_chart(fig_pos, use_container_width=True)

        # ── TAB 3: Simulación Completa ────────────────────────────────────────
        with tab3:
            if "df_sim" not in st.session_state:
                st.session_state.df_sim    = None
                st.session_state.df_resumen = None

            if st.button("▶ Ejecutar simulación completa", key="btn_sim"):
                with st.spinner("Simulando subastas... puede tomar unos segundos."):
                    st.session_state.df_sim    = simular(df_plan, df_competidores, df_mercado)
                    st.session_state.df_resumen = resumen_resultados(st.session_state.df_sim)

            if st.session_state.df_sim is not None:
                df_sim    = st.session_state.df_sim
                df_resumen = st.session_state.df_resumen

                st.success("Simulación completada")

                total_gasto      = df_resumen["gasto"].sum()
                total_impresiones = df_resumen["impresiones"].sum()
                total_clics      = df_resumen["clics"].sum()
                total_leads      = df_resumen["leads"].sum()
                total_ventas     = df_resumen["ventas"].sum()
                total_ingresos   = df_resumen["ingresos"].sum()
                roas_total       = total_ingresos / total_gasto if total_gasto > 0 else 0

                # — Métricas con semáforo y tooltips —
                presupuesto_total_plan = df_plan["presupuesto"].sum()
                pct_gasto = total_gasto / presupuesto_total_plan if presupuesto_total_plan > 0 else 0

                col1, col2, col3, col4 = st.columns(4)
                col1.metric(
                    "Gasto ejecutado", f"S/ {total_gasto:,.2f}",
                    delta=f"{pct_gasto:.0%} del presupuesto",
                    help="Gasto total consumido de todas las campañas. El 100 % es ideal; menos indica que el presupuesto no se agotó (puede ser positivo o negativo)."
                )
                col2.metric("Impresiones", f"{total_impresiones:,.0f}",
                            help="Número de subastas ganadas = anuncios mostrados.")
                col3.metric("Clics", f"{total_clics:,.0f}",
                            help="Usuarios que hicieron clic en el anuncio.")
                col4.metric("Leads", f"{total_leads:,.0f}",
                            help="Usuarios que completaron una acción (formulario, registro, etc.).")

                col5, col6, col7, col8 = st.columns(4)
                col5.metric("Ventas", f"{total_ventas:,.0f}",
                            help="Conversiones finales con ingreso generado.")
                col6.metric("Ingresos", f"S/ {total_ingresos:,.2f}",
                            help="Ingresos totales atribuidos a las campañas.")

                sem_roas = semaforo(roas_total, 3, 1)
                col7.metric(
                    f"ROAS {sem_roas}", f"{roas_total:.2f}",
                    help="🟢 ≥ 3 (rentable) · 🟡 1–3 (recuperas inversión) · 🔴 < 1 (pérdida).\nROAS = Ingresos / Gasto."
                )
                col8.metric("Subastas simuladas", f"{len(df_sim):,.0f}",
                            help="Total de subastas procesadas en la simulación.")

                # — Resumen por campaña con colores —
                st.subheader("Resumen por plataforma y campaña")
                guia(
                    "Verde = saludable · Amarillo = mejorable · Rojo = acción urgente. "
                    "Enfócate primero en Win Rate y ROAS.",
                    "**Win Rate**: % de subastas ganadas. Menos del 25 % → sube puja o mejora calidad.\n\n"
                    "**ROAS**: ingresos por cada sol invertido. ROAS 1 = punto de equilibrio.\n\n"
                    "**CTR Real**: % de impresiones que generan clic. Por debajo del 0.5 % es señal de creatividad débil.\n\n"
                    "**CPC Real**: costo por clic efectivo. Compáralo con el CPC promedio del mercado en la hoja `mercado`."
                )
                cols_mostrar = ["plataforma", "campaña", "subastas", "win_rate",
                                "impresiones", "clics", "leads", "ventas",
                                "gasto", "ingresos", "ctr_real", "cpc_real", "cpl_real", "cpa_real", "roas"]
                st.dataframe(
                    estilo_tabla_resumen(df_resumen[cols_mostrar]),
                    use_container_width=True
                )

                df_diario = resumen_diario(df_sim)
                presupuesto_diario_ref = presupuesto_total_plan / df_plan["dias"].max()

                # — Gasto diario —
                st.subheader("Evolución diaria del gasto")
                guia(
                    "Las barras deben oscilar alrededor de la línea naranja (presupuesto diario objetivo). "
                    "Días muy bajos pueden indicar que los competidores están ganando las subastas.",
                    "- **Barras azules** = gasto real cada día.\n"
                    "- **Línea naranja** = cuánto debería gastarse por día para ejecutar el presupuesto completo.\n"
                    "- **Línea verde** = gasto acumulado.\n\n"
                    "Si las barras caen sistemáticamente por debajo de la línea naranja, "
                    "la puja es insuficiente o la calidad es baja."
                )
                fig_gasto = fig_base("Gasto diario vs. objetivo")
                fig_gasto.add_trace(go.Bar(
                    x=df_diario["dia"], y=df_diario["gasto"],
                    name="Gasto diario", marker_color=COLORES["alumno"], opacity=0.75
                ))
                fig_gasto.add_trace(go.Scatter(
                    x=df_diario["dia"], y=df_diario["gasto_acumulado"],
                    name="Gasto acumulado", line=dict(color=COLORES["ok"], width=2), yaxis="y2"
                ))
                añadir_linea_referencia(fig_gasto, presupuesto_diario_ref,
                                        "Presupuesto diario objetivo", COLORES["warning"])
                fig_gasto.update_layout(
                    yaxis=dict(title="Gasto diario (S/)"),
                    yaxis2=dict(title="Acumulado (S/)", overlaying="y", side="right",
                                showgrid=False),
                    barmode="group"
                )
                st.plotly_chart(fig_gasto, use_container_width=True)

                # — KPIs diarios —
                st.subheader("Embudo diario: Impresiones → Clics → Leads")
                guia(
                    "Cada etapa del embudo debe reducirse de forma razonable. "
                    "Si los clics caen mucho respecto a las impresiones, el anuncio no convence.",
                    "- **Impresiones**: subastas ganadas (el anuncio se mostró).\n"
                    "- **Clics**: usuarios que mostraron interés (CTR = Clics / Impresiones).\n"
                    "- **Leads**: usuarios que tomaron acción (CVR = Leads / Clics).\n\n"
                    "La tendencia a la baja hacia el final puede reflejar fatiga creativa (CTR cae). "
                    "Es normal; lo importante es que no sea una caída abrupta."
                )
                fig_kpi = fig_base("Embudo diario de rendimiento")
                for col, color, dash in [
                    ("impresiones", COLORES["alumno"],     "solid"),
                    ("clics",       COLORES["ok"],         "solid"),
                    ("leads",       COLORES["accent"],     "dash"),
                ]:
                    fig_kpi.add_trace(go.Scatter(
                        x=df_diario["dia"], y=df_diario[col],
                        name=col.capitalize(), mode="lines",
                        line=dict(color=color, dash=dash, width=2)
                    ))
                fig_kpi.update_layout(yaxis_title="Unidades")
                st.plotly_chart(fig_kpi, use_container_width=True)

                # — Win Rate diario —
                st.subheader("Win Rate diario")
                guia(
                    "Idealmente siempre por encima del 40 %. "
                    "Si cae por debajo del 25 % (línea roja), la campaña pierde más subastas de las que gana.",
                    "**Win Rate** = subastas ganadas / total de subastas del día.\n\n"
                    "- 🟢 **> 50 %** → posición dominante en el mercado.\n"
                    "- 🟡 **25–50 %** → competitivo pero con margen de mejora.\n"
                    "- 🔴 **< 25 %** → la puja o calidad es insuficiente; revisa ambas.\n\n"
                    "Las fluctuaciones día a día son normales (ruido de mercado). "
                    "Lo que importa es la tendencia general."
                )
                fig_wr = fig_base("Win Rate diario")
                fig_wr.add_trace(go.Scatter(
                    x=df_diario["dia"], y=df_diario["win_rate"],
                    name="Win Rate", mode="lines+markers",
                    line=dict(color=COLORES["alumno"], width=2),
                    marker=dict(size=5)
                ))
                fig_wr.add_hrect(y0=0.50, y1=1.0,
                                 fillcolor=COLORES["ok"], opacity=0.06, line_width=0)
                fig_wr.add_hrect(y0=0.25, y1=0.50,
                                 fillcolor=COLORES["warning"], opacity=0.06, line_width=0)
                fig_wr.add_hrect(y0=0.0, y1=0.25,
                                 fillcolor=COLORES["bad"], opacity=0.06, line_width=0)
                añadir_linea_referencia(fig_wr, 0.25, "⚠ Umbral mínimo (25 %)", COLORES["bad"])
                añadir_linea_referencia(fig_wr, 0.50, "✓ Zona saludable (50 %)", COLORES["ok"], "dot")
                fig_wr.update_layout(yaxis_tickformat=".0%", yaxis_range=[0, 1],
                                     yaxis_title="Win Rate")
                st.plotly_chart(fig_wr, use_container_width=True)

                # — Gasto y win rate por campaña —
                col_g1, col_g2 = st.columns(2)

                with col_g1:
                    st.markdown("#### Distribución de gasto por plataforma")
                    guia("Verifica que el gasto se distribuye según tu plan.")
                    gasto_plat = df_resumen.groupby("plataforma")["gasto"].sum().reset_index()
                    fig_gp = px.pie(gasto_plat, names="plataforma", values="gasto",
                                    color_discrete_sequence=px.colors.qualitative.Set2)
                    fig_gp.update_traces(textinfo="label+percent", hole=0.3)
                    fig_gp.update_layout(height=320, margin=dict(t=10, b=10))
                    st.plotly_chart(fig_gp, use_container_width=True)

                with col_g2:
                    st.markdown("#### Win Rate por campaña")
                    guia("Verde ≥ 50 % · Amarillo 25–50 % · Rojo < 25 %")
                    wr_camp = df_resumen[["campaña", "win_rate"]].copy()
                    wr_camp["color"] = wr_camp["win_rate"].apply(
                        lambda v: COLORES["ok"] if v >= 0.5 else (COLORES["warning"] if v >= 0.25 else COLORES["bad"])
                    )
                    fig_wrc = fig_base("Win Rate por campaña", alto=320)
                    fig_wrc.add_trace(go.Bar(
                        x=wr_camp["campaña"], y=wr_camp["win_rate"],
                        marker_color=wr_camp["color"],
                        text=wr_camp["win_rate"].apply(lambda v: f"{v:.0%}"),
                        textposition="outside"
                    ))
                    añadir_linea_referencia(fig_wrc, 0.25, "25 % mínimo", COLORES["bad"])
                    fig_wrc.update_layout(yaxis_tickformat=".0%", yaxis_range=[0, 1.1],
                                         showlegend=False)
                    st.plotly_chart(fig_wrc, use_container_width=True)

                st.subheader("Dataset generado (primeras 1 000 filas)")
                st.dataframe(df_sim.head(1000), use_container_width=True)

                csv = df_sim.to_csv(index=False).encode("utf-8")
                st.download_button(
                    "Descargar dataset simulado", csv,
                    "dataset_simulado.csv", "text/csv"
                )

                st.subheader("Alertas automáticas")
                for _, row in df_resumen.iterrows():
                    if row["win_rate"] < 0.25:
                        st.warning(
                            f"**{row['campaña']}** en {row['plataforma']}: "
                            f"win rate bajo ({row['win_rate']:.1%}). La puja o calidad puede ser insuficiente."
                        )
                    if row["ctr_real"] < 0.005 and row["impresiones"] > 0:
                        st.warning(
                            f"**{row['campaña']}** en {row['plataforma']}: "
                            f"CTR real bajo ({row['ctr_real']:.2%}). Revisar creatividad, segmentación o mensaje."
                        )
                    if row["roas"] < 1 and row["ventas"] > 0:
                        st.warning(
                            f"**{row['campaña']}** en {row['plataforma']}: "
                            f"ROAS menor a 1. La campaña no recupera la inversión."
                        )

        # ── TAB 4: Análisis de Sensibilidad ──────────────────────────────────
        with tab4:
            st.subheader("Análisis de Sensibilidad de Puja")
            st.markdown(
                "Compara el rendimiento a **distintos niveles de puja** (0.5× – 2×). "
                "La simulación incluye todos los efectos realistas: fatiga, aprendizaje y "
                "agotamiento de presupuesto de competidores."
            )

            camp_sens_sel = st.selectbox("Campaña", df_plan["campaña"].tolist(), key="sel_sens")
            camp_sens_row = df_plan[df_plan["campaña"] == camp_sens_sel].iloc[0]
            st.caption(f"Puja base actual: **{camp_sens_row['puja_base']}**")

            if st.button("▶ Analizar sensibilidad", key="btn_sens"):
                with st.spinner("Ejecutando 7 simulaciones con distintas pujas..."):
                    df_sens = analizar_sensibilidad_puja(camp_sens_row, df_competidores, df_mercado)

                st.success("Análisis completado")
                guia(
                    "Busca el punto donde el ROAS es máximo sin que el CPC se dispare. "
                    "Subir la puja indefinidamente NO siempre mejora la rentabilidad.",
                    "La tabla muestra 7 escenarios desde la mitad hasta el doble de tu puja base.\n\n"
                    "- **Win Rate** sube al subir la puja (más subastas ganadas).\n"
                    "- **CPC Real** también sube (pagas más por cada clic).\n"
                    "- **ROAS** puede bajar en pujas muy altas porque el costo crece más rápido que los ingresos.\n\n"
                    "El punto óptimo está donde el ROAS deja de crecer pero el Win Rate todavía sube."
                )
                st.dataframe(df_sens, use_container_width=True, hide_index=True)

                mejor_roas = df_sens.loc[df_sens["ROAS"].idxmax()]
                mejor_wr   = df_sens.loc[df_sens["Win Rate"].idxmax()]

                st.info(
                    f"🏆 **Para maximizar ROAS** → puja `{mejor_roas['Multiplicador']}` "
                    f"(ROAS: {mejor_roas['ROAS']:.2f})  \n"
                    f"📊 **Para maximizar Win Rate** → puja `{mejor_wr['Multiplicador']}` "
                    f"(Win Rate: {mejor_wr['Win Rate']:.1%})"
                )

                col_s1, col_s2 = st.columns(2)
                with col_s1:
                    st.markdown("#### Win Rate vs. nivel de puja")
                    guia("A mayor puja, mayor win rate — pero el costo también sube.")
                    idx_opt_wr = df_sens["Win Rate"].idxmax()
                    colores_wr = [
                        COLORES["ok"] if i == idx_opt_wr else COLORES["alumno"]
                        for i in df_sens.index
                    ]
                    fig_wr_s = fig_base("Win Rate por multiplicador de puja")
                    fig_wr_s.add_trace(go.Bar(
                        x=df_sens["Multiplicador"], y=df_sens["Win Rate"],
                        marker_color=colores_wr,
                        text=df_sens["Win Rate"].apply(lambda v: f"{v:.0%}"),
                        textposition="outside"
                    ))
                    añadir_linea_referencia(fig_wr_s, 0.25, "Mínimo recomendado", COLORES["bad"])
                    fig_wr_s.update_layout(yaxis_tickformat=".0%", yaxis_range=[0, 1.1],
                                           showlegend=False)
                    st.plotly_chart(fig_wr_s, use_container_width=True)

                with col_s2:
                    st.markdown("#### ROAS vs. nivel de puja")
                    guia("El ROAS no siempre crece con la puja. Encuentra el pico.")
                    idx_opt_roas = df_sens["ROAS"].idxmax()
                    colores_roas = [
                        COLORES["ok"] if i == idx_opt_roas else COLORES["alumno"]
                        for i in df_sens.index
                    ]
                    fig_roas_s = fig_base("ROAS por multiplicador de puja")
                    fig_roas_s.add_trace(go.Bar(
                        x=df_sens["Multiplicador"], y=df_sens["ROAS"],
                        marker_color=colores_roas,
                        text=df_sens["ROAS"].apply(lambda v: f"{v:.2f}"),
                        textposition="outside"
                    ))
                    añadir_linea_referencia(fig_roas_s, 1.0, "Punto de equilibrio (ROAS = 1)",
                                           COLORES["bad"])
                    añadir_linea_referencia(fig_roas_s, 3.0, "ROAS saludable (3x)",
                                           COLORES["ok"], "dot")
                    fig_roas_s.update_layout(showlegend=False, yaxis_title="ROAS")
                    st.plotly_chart(fig_roas_s, use_container_width=True)

                st.markdown("#### Volumen generado según nivel de puja")
                guia("Con pujas bajas ahorras dinero pero pierces volumen (menos clics y leads).")
                fig_vol = fig_base("Impresiones / Clics / Leads por nivel de puja", alto=320)
                for col, color in [("Impresiones", COLORES["alumno"]),
                                   ("Clics", COLORES["ok"]),
                                   ("Leads", COLORES["accent"])]:
                    fig_vol.add_trace(go.Scatter(
                        x=df_sens["Multiplicador"], y=df_sens[col],
                        name=col, mode="lines+markers",
                        line=dict(color=color, width=2)
                    ))
                st.plotly_chart(fig_vol, use_container_width=True)

        # ── TAB 5: Dinámica de Campaña ────────────────────────────────────────
        with tab5:
            st.subheader("Dinámica de Campaña")
            st.markdown(
                "Esta pestaña visualiza los **mecanismos de realismo** que operan dentro "
                "de la simulación: aprendizaje algorítmico, fatiga creativa, bid adjustment "
                "automático y patrón de tráfico semanal."
            )

            if st.session_state.df_sim is None:
                st.info("Primero ejecuta la **Simulación Completa** en la pestaña 🚀.")
            else:
                df_sim    = st.session_state.df_sim
                df_diario = resumen_diario(df_sim)

                # — Patrón de tráfico por día de semana —
                st.markdown("### 📅 Patrón de tráfico semanal")
                guia(
                    "La simulación aumenta o reduce las subastas disponibles cada día según este patrón. "
                    "Martes y miércoles son los días de mayor actividad.",
                    "Este multiplicador se aplica sobre `subastas_diarias` de la hoja `mercado`.\n\n"
                    "Ejemplo: si el mercado tiene 100 subastas/día y es miércoles (×1.15), "
                    "ese día habrá 115 subastas disponibles.\n\n"
                    "En B2C el patrón suele ser inverso (fin de semana sube). "
                    "El multiplicador actual modela un mercado B2B."
                )
                dow_df = pd.DataFrame({"Día": DOW_LABELS, "Multiplicador": DOW_TRAFFIC})
                fig_dow = fig_base("Tráfico relativo por día de semana", alto=300)
                fig_dow.add_trace(go.Bar(
                    x=dow_df["Día"], y=dow_df["Multiplicador"],
                    marker_color=[COLORES["ok"] if v >= 1.0 else COLORES["warning"] for v in DOW_TRAFFIC],
                    text=[f"×{v}" for v in DOW_TRAFFIC], textposition="outside"
                ))
                añadir_linea_referencia(fig_dow, 1.0, "Base (×1.0)", COLORES["reference"], "dot")
                fig_dow.update_layout(showlegend=False, yaxis_title="Multiplicador de subastas")
                st.plotly_chart(fig_dow, use_container_width=True)

                # — Learning phase + fatiga creativa —
                st.markdown("### 📈 Curva de aprendizaje y fatiga creativa")
                guia(
                    "Al inicio la campaña rinde menos (algoritmo aprendiendo). "
                    "Hacia el final rinde menos también (audiencia saturada). El pico es en el medio.",
                    "**Factor aprendizaje**: el algoritmo de la plataforma necesita datos para optimizar la entrega. "
                    "Los primeros días el rendimiento está al 60 %; al terminar la fase de aprendizaje llega al 100 %.\n\n"
                    "**Factor fatiga**: el CTR cae progresivamente porque los mismos usuarios ven el mismo anuncio "
                    "varias veces (banner blindness). Meta y TikTok tienen mayor fatiga que Google.\n\n"
                    "**Factor neto** = aprendizaje × fatiga: refleja la eficiencia real del CTR cada día. "
                    "La curva sube al inicio y luego baja gradualmente."
                )
                curvas = df_diario[["dia", "factor_aprendizaje", "factor_fatiga"]].copy()
                curvas["factor_neto"] = (curvas["factor_aprendizaje"] * curvas["factor_fatiga"]).round(3)

                # Detectar fin de fase de aprendizaje (primer día donde aprendizaje ≈ 1)
                fin_aprendizaje = curvas[curvas["factor_aprendizaje"] >= 0.99]["dia"].min()

                fig_lf = fig_base("Aprendizaje · Fatiga · Eficiencia neta del CTR")
                if pd.notna(fin_aprendizaje):
                    añadir_zona_vertical(fig_lf, 1, fin_aprendizaje,
                                         "Fase de aprendizaje", "rgba(33,150,243,0.07)")
                fig_lf.add_trace(go.Scatter(
                    x=curvas["dia"], y=curvas["factor_aprendizaje"],
                    name="Aprendizaje", mode="lines",
                    line=dict(color=COLORES["alumno"], width=2, dash="dot")
                ))
                fig_lf.add_trace(go.Scatter(
                    x=curvas["dia"], y=curvas["factor_fatiga"],
                    name="Fatiga creativa", mode="lines",
                    line=dict(color=COLORES["warning"], width=2, dash="dash")
                ))
                fig_lf.add_trace(go.Scatter(
                    x=curvas["dia"], y=curvas["factor_neto"],
                    name="Eficiencia neta", mode="lines",
                    line=dict(color=COLORES["ok"], width=3)
                ))
                añadir_linea_referencia(fig_lf, 1.0, "Rendimiento base (100 %)",
                                        COLORES["reference"], "dot")
                fig_lf.update_layout(yaxis_title="Factor (1.0 = 100 %)",
                                     yaxis_range=[0.4, 1.1])
                st.plotly_chart(fig_lf, use_container_width=True)

                # — Bid Adjustment automático —
                camp_list = df_sim["campaña"].unique().tolist()
                camp_bid_sel = st.selectbox("Ver bid adjustment de campaña:", camp_list, key="sel_bid")

                df_camp_plan = df_plan[df_plan["campaña"] == camp_bid_sel].iloc[0]
                puja_base_orig = float(df_camp_plan["puja_base"])

                df_camp_bid = df_sim[df_sim["campaña"] == camp_bid_sel].groupby("dia").agg(
                    puja_ajustada=("puja_ajustada", "mean")
                ).reset_index()

                st.markdown(f"### 🤖 Bid Adjustment Automático — {camp_bid_sel}")
                guia(
                    "Para campañas de conversión, el simulador ajusta la puja diariamente. "
                    "Si el CPA es alto → la puja baja. Si el CPA es eficiente → la puja sube.",
                    "Este mecanismo replica las **estrategias de puja automáticas** (Target CPA) "
                    "que ofrecen Google y Meta.\n\n"
                    "El CPA objetivo se calcula como el 33 % del ticket promedio. "
                    "Si el CPA real supera ese valor, la plataforma reduce la puja para no perder dinero.\n\n"
                    "- **Línea azul**: puja real usada cada día (después del ajuste).\n"
                    "- **Línea naranja discontinua**: puja base original del plan.\n\n"
                    "Si la línea azul está sistemáticamente por debajo de la naranja, "
                    "el CPA real está siendo más alto que el objetivo → revisa la tasa de conversión."
                )
                fig_bid = fig_base(f"Puja ajustada vs. puja base — {camp_bid_sel}")
                fig_bid.add_trace(go.Scatter(
                    x=df_camp_bid["dia"], y=df_camp_bid["puja_ajustada"],
                    name="Puja ajustada", mode="lines+markers",
                    line=dict(color=COLORES["alumno"], width=2),
                    marker=dict(size=4)
                ))
                añadir_linea_referencia(fig_bid, puja_base_orig,
                                        f"Puja base del plan (S/ {puja_base_orig:.4f})",
                                        COLORES["warning"])
                fig_bid.update_layout(yaxis_title="Puja (S/)")
                st.plotly_chart(fig_bid, use_container_width=True)

                # — Competidores activos —
                st.markdown("### 👥 Competidores activos por subasta")
                guia(
                    "Menos competidores activos = mercado menos saturado = pujas más baratas. "
                    "Esto ocurre cuando los rivales agotan su presupuesto diario.",
                    "Cada competidor tiene un presupuesto diario estimado. "
                    "Cuando lo agota, sale del mercado por ese día.\n\n"
                    "Adicionalmente, cada competidor tiene solo un 82 % de probabilidad de puja en cada subasta "
                    "(no todos aparecen en todas las subastas, como en el mercado real).\n\n"
                    "- Si la curva cae a medida que avanza el día, los competidores están agotando presupuesto.\n"
                    "- Si la curva es plana, los competidores tienen presupuesto suficiente para competir todo el día."
                )
                n_comp_total = len(df_competidores[df_competidores["plataforma"].isin(df_sim["plataforma"].unique())])
                fig_comp = fig_base("Número promedio de competidores activos por subasta")
                fig_comp.add_trace(go.Scatter(
                    x=df_diario["dia"], y=df_diario["n_competidores"],
                    name="Competidores activos", mode="lines+markers",
                    line=dict(color=COLORES["bad"], width=2),
                    fill="tozeroy", fillcolor="rgba(244,67,54,0.07)"
                ))
                añadir_linea_referencia(fig_comp, n_comp_total,
                                        f"Total posible ({n_comp_total})", COLORES["reference"])
                fig_comp.update_layout(yaxis_title="Competidores promedio", yaxis_rangemode="tozero")
                st.plotly_chart(fig_comp, use_container_width=True)

                # — Win Rate por día de semana —
                st.markdown("### 📆 Win Rate por día de semana")
                guia(
                    "Identifica en qué días ganas más subastas. "
                    "Puedes usar esto para concentrar más presupuesto en los días favorables.",
                    "Los días con más tráfico (Mié) tienen más subastas disponibles, "
                    "pero también más competencia.\n\n"
                    "Si el Win Rate es más alto en fines de semana, podría ser porque "
                    "los competidores agotan presupuesto antes y dejan el campo libre."
                )
                wr_dow = df_sim.groupby("dia_semana").agg(
                    ganadas=("gano_alumno", "sum"),
                    total  =("subasta_id",  "count")
                ).reset_index()
                wr_dow["win_rate"] = wr_dow["ganadas"] / wr_dow["total"]
                wr_dow["dia_semana"] = pd.Categorical(wr_dow["dia_semana"],
                                                      categories=DOW_LABELS, ordered=True)
                wr_dow = wr_dow.sort_values("dia_semana")
                avg_wr = wr_dow["win_rate"].mean()

                fig_wr_dow = fig_base("Win Rate por día de semana", alto=320)
                fig_wr_dow.add_trace(go.Bar(
                    x=wr_dow["dia_semana"], y=wr_dow["win_rate"],
                    marker_color=[
                        COLORES["ok"] if v >= 0.5 else (COLORES["warning"] if v >= 0.25 else COLORES["bad"])
                        for v in wr_dow["win_rate"]
                    ],
                    text=wr_dow["win_rate"].apply(lambda v: f"{v:.0%}"),
                    textposition="outside"
                ))
                añadir_linea_referencia(fig_wr_dow, avg_wr,
                                        f"Promedio general ({avg_wr:.0%})", COLORES["alumno"], "dot")
                fig_wr_dow.update_layout(yaxis_tickformat=".0%", yaxis_range=[0, 1.1],
                                         showlegend=False)
                st.plotly_chart(fig_wr_dow, use_container_width=True)
