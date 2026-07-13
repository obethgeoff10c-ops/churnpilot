"""
ChurnSense AI — Premium SaaS Dashboard
Design: Glassmorphism · Animated gradient mesh · Indigo / Rose / Jade palette
Aesthetic risk: Drifting radial orbs that make glassmorphism cards float in signal space.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sqlite3
import os

# ─── PAGE CONFIG (must be FIRST streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="ChurnSense AI · Dashboard",
    page_icon="🔮",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── PATHS ────────────────────────────────────────────────────────────────────
DB_PATH = os.path.join(os.path.dirname(__file__), "data", "churnsense.db")

# ─── DATA HELPERS ─────────────────────────────────────────────────────────────

@st.cache_data(ttl=60)
def load_customers():
    try:
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query("SELECT * FROM customers LIMIT 500", conn)
        conn.close()
        return df
    except Exception:
        return pd.DataFrame()


@st.cache_data(ttl=60)
def load_predictions():
    try:
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query(
            """
            SELECT p.*, c.fatura_mensal, c.contrato, c.segment
            FROM predictions p
            LEFT JOIN customers c ON p.customer_id = c.customer_id
            ORDER BY p.prediction_date DESC LIMIT 200
            """,
            conn,
        )
        conn.close()
        return df
    except Exception:
        return pd.DataFrame()


def compute_kpis(df_cust: pd.DataFrame, df_pred: pd.DataFrame):
    total = len(df_cust) if not df_cust.empty else 1000
    mrr = float(df_cust["fatura_mensal"].sum()) if not df_cust.empty else 68_400.0
    high_risk = (
        len(df_pred[df_pred["risk_tier"] == "High Risk"])
        if not df_pred.empty
        else 152
    )
    return total, mrr, high_risk, 0.814


def mrr_trend(base: float):
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul"]
    vals = [base * f for f in [0.78, 0.83, 0.87, 0.91, 0.95, 0.98, 1.0]]
    return months, vals


# ─── CSS ──────────────────────────────────────────────────────────────────────

PREMIUM_CSS = """
<style>
/* ── FONTS ──────────────────────────────────────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

/* ── DARK MODE TOKENS ───────────────────────────────────────────────────────── */
:root {
  --bg-base:       #080910;
  --bg-elevated:   #0F1117;
  --bg-surface:    rgba(255,255,255,0.04);
  --bg-hover:      rgba(255,255,255,0.07);
  --border-subtle: rgba(255,255,255,0.07);
  --border-strong: rgba(255,255,255,0.14);

  --indigo:        #818CF8;
  --indigo-glow:   rgba(129,140,248,0.18);
  --indigo-dim:    rgba(129,140,248,0.12);
  --rose:          #FB7185;
  --rose-glow:     rgba(251,113,133,0.18);
  --rose-dim:      rgba(251,113,133,0.12);
  --jade:          #34D399;
  --jade-dim:      rgba(52,211,153,0.12);
  --amber:         #FBBF24;
  --amber-dim:     rgba(251,191,36,0.12);
  --violet:        #A78BFA;
  --violet-dim:    rgba(167,139,250,0.12);

  --text-primary:  #F1F5F9;
  --text-secondary:#94A3B8;
  --text-muted:    #475569;

  --blur:          blur(22px);
  --radius-sm:     10px;
  --radius:        18px;
  --radius-lg:     24px;
  --shadow-card:   0 4px 24px rgba(0,0,0,0.4), 0 1px 3px rgba(0,0,0,0.2);
  --shadow-lift:   0 16px 48px rgba(0,0,0,0.55), 0 2px 8px rgba(0,0,0,0.3);

  --font:          'Inter', -apple-system, sans-serif;
  --font-mono:     'JetBrains Mono', monospace;
  --ease:          cubic-bezier(0.16, 1, 0.3, 1);
}

/* ── HIDE ALL STREAMLIT CHROME ──────────────────────────────────────────────── */
#MainMenu, footer,
header[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
.stDeployButton { display:none !important; }

/* ── APP SHELL & ANIMATED ORB MESH BACKGROUND ───────────────────────────────── */
.stApp {
  background: var(--bg-base) !important;
  font-family: var(--font) !important;
  color: var(--text-primary) !important;
  position: relative;
  overflow-x: hidden;
}

/* Orb 1 — top-left, indigo */
.stApp::before {
  content: '';
  position: fixed;
  top: -20%;  left: -12%;
  width: 55vw; height: 55vw;
  background: radial-gradient(circle, rgba(99,102,241,0.18) 0%, transparent 70%);
  border-radius: 50%;
  animation: floatOrb1 20s ease-in-out infinite;
  pointer-events: none;
  z-index: 0;
}

/* Orb 2 — bottom-right, violet */
.stApp::after {
  content: '';
  position: fixed;
  bottom: -18%; right: -12%;
  width: 48vw; height: 48vw;
  background: radial-gradient(circle, rgba(167,139,250,0.14) 0%, transparent 70%);
  border-radius: 50%;
  animation: floatOrb2 26s ease-in-out infinite;
  pointer-events: none;
  z-index: 0;
}

/* Orb 3 — center-right, rose (subtle) */
.orb-rose {
  position: fixed;
  top: 30%; right: -5%;
  width: 30vw; height: 30vw;
  background: radial-gradient(circle, rgba(236,72,153,0.09) 0%, transparent 70%);
  border-radius: 50%;
  animation: floatOrb3 15s ease-in-out infinite;
  pointer-events: none;
  z-index: 0;
}

/* ── MAIN CONTENT ───────────────────────────────────────────────────────────── */
.main .block-container {
  padding: 0 2rem 3rem 2rem !important;
  max-width: 100% !important;
  position: relative;
  z-index: 1;
}
section.main { background: transparent !important; }

/* ── SIDEBAR — GLASS PANEL ──────────────────────────────────────────────────── */
section[data-testid="stSidebar"] {
  background: rgba(10,11,16,0.88) !important;
  backdrop-filter: var(--blur) !important;
  -webkit-backdrop-filter: var(--blur) !important;
  border-right: 1px solid var(--border-subtle) !important;
  box-shadow: 4px 0 28px rgba(0,0,0,0.35) !important;
}
section[data-testid="stSidebar"] > div,
section[data-testid="stSidebar"] .block-container {
  padding: 0 !important;
}

/* Sidebar brand */
.sb-brand {
  padding: 1.75rem 1.5rem 1.25rem;
  border-bottom: 1px solid var(--border-subtle);
}
.sb-brand-row {
  display: flex; align-items: center; gap: 10px;
}
.sb-icon {
  width: 38px; height: 38px;
  background: linear-gradient(135deg, #6366F1, #A78BFA);
  border-radius: 11px;
  display: flex; align-items: center; justify-content: center;
  font-size: 19px; flex-shrink: 0;
  box-shadow: 0 4px 14px rgba(99,102,241,0.4);
}
.sb-name {
  font-size: 16px; font-weight: 700;
  color: var(--text-primary); letter-spacing: -0.02em;
}
.sb-tag {
  font-size: 10px; font-weight: 600;
  color: var(--text-muted); letter-spacing: 0.08em;
  text-transform: uppercase;
}

/* Sidebar profile pill */
.sb-profile {
  margin: 0.75rem 1rem 0.25rem;
  padding: 0.75rem 1rem;
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  display: flex; align-items: center; gap: 10px;
}
.sb-avatar {
  width: 32px; height: 32px;
  background: linear-gradient(135deg, var(--indigo), var(--violet));
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 13px; font-weight: 700; color: white; flex-shrink: 0;
}
.sb-pname { font-size: 13px; font-weight: 600; color: var(--text-primary); line-height:1.2; }
.sb-prole { font-size: 11px; color: var(--text-muted); line-height:1.2; }

/* Sidebar nav section label */
.sb-nav-label {
  padding: 0.85rem 1.5rem 0.3rem;
  font-size: 10px; font-weight: 600;
  letter-spacing: 0.1em; text-transform: uppercase;
  color: var(--text-muted);
}

/* Sidebar bottom strip */
.sb-bottom {
  padding: 1rem 1.5rem 1.5rem;
  border-top: 1px solid var(--border-subtle);
  font-size: 11px; color: var(--text-muted);
  text-align: center;
}

/* ── STREAMLIT OPTION MENU OVERRIDES ─────────────────────────────────────────── */
.nav-link {
  border-radius: var(--radius-sm) !important;
  font-size: 13.5px !important; font-weight: 500 !important;
  color: var(--text-secondary) !important;
  transition: all 0.2s var(--ease) !important;
  padding: 0.6rem 1rem !important; margin: 2px 0 !important;
  font-family: var(--font) !important;
}
.nav-link:hover {
  background: var(--bg-hover) !important;
  color: var(--text-primary) !important;
}
.nav-link.nav-link-selected {
  background: var(--indigo-dim) !important;
  color: var(--indigo) !important; font-weight: 600 !important;
}
.nav-link .icon { color: var(--text-muted) !important; }
.nav-link.nav-link-selected .icon { color: var(--indigo) !important; }

/* ── TOP NAVBAR ──────────────────────────────────────────────────────────────── */
.top-navbar {
  position: sticky; top: 0; z-index: 50;
  display: flex; align-items: center; justify-content: space-between;
  padding: 1rem 0; margin-bottom: 1.75rem;
  border-bottom: 1px solid var(--border-subtle);
  backdrop-filter: var(--blur); -webkit-backdrop-filter: var(--blur);
}
.nav-left {}
.nav-greeting {
  font-size: 21px; font-weight: 700;
  color: var(--text-primary); letter-spacing: -0.025em; line-height: 1.2;
}
.nav-crumb {
  font-size: 12px; color: var(--text-muted); margin-top: 2px;
}
.nav-right {
  display: flex; align-items: center; gap: 8px;
}
.nav-search {
  display: flex; align-items: center; gap: 8px;
  padding: 0.5rem 1rem;
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle); border-radius: 100px;
  font-size: 13px; color: var(--text-muted);
  cursor: pointer; min-width: 200px;
  transition: all 0.2s var(--ease);
}
.nav-search:hover { background: var(--bg-hover); border-color: var(--border-strong); }
.nav-kbd {
  margin-left: auto; font-size: 10px;
  font-family: var(--font-mono); opacity: 0.45;
}
.nav-btn {
  width: 36px; height: 36px;
  display: flex; align-items: center; justify-content: center;
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle); border-radius: 10px;
  font-size: 16px; cursor: pointer;
  transition: all 0.2s var(--ease); position: relative;
}
.nav-btn:hover { background: var(--bg-hover); border-color: var(--border-strong); }
.notif-dot {
  position: absolute; top: 7px; right: 7px;
  width: 7px; height: 7px;
  background: var(--rose); border-radius: 50%;
  border: 1.5px solid var(--bg-base);
  animation: pulseDot 2.2s ease-in-out infinite;
}
.nav-avatar {
  width: 36px; height: 36px;
  background: linear-gradient(135deg, #6366F1, #A78BFA);
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 14px; font-weight: 700; color: white; cursor: pointer;
  border: 2px solid var(--border-strong);
  transition: all 0.2s var(--ease);
}
.nav-avatar:hover { border-color: var(--indigo); box-shadow: 0 0 0 3px var(--indigo-dim); }

/* ── HERO ────────────────────────────────────────────────────────────────────── */
.hero {
  background: linear-gradient(135deg,
    rgba(99,102,241,0.12) 0%,
    rgba(167,139,250,0.08) 50%,
    rgba(236,72,153,0.06) 100%);
  border: 1px solid var(--border-subtle); border-radius: var(--radius-lg);
  padding: 2rem 2.5rem; margin-bottom: 1.75rem;
  backdrop-filter: var(--blur); -webkit-backdrop-filter: var(--blur);
  position: relative; overflow: hidden;
  animation: fadeUp 0.55s var(--ease) both;
}
.hero::before {
  content: '';
  position: absolute; top: -1px; left: 0; right: 0; height: 1px;
  background: linear-gradient(90deg, transparent, rgba(129,140,248,0.55), transparent);
}
.hero-badge {
  display: inline-flex; align-items: center; gap: 6px;
  padding: 4px 11px;
  background: rgba(52,211,153,0.1); border: 1px solid rgba(52,211,153,0.2);
  border-radius: 100px; font-size: 11px; font-weight: 600;
  color: var(--jade); letter-spacing: 0.02em; margin-bottom: 0.9rem;
}
.hero-badge-dot {
  width: 6px; height: 6px; background: var(--jade); border-radius: 50%;
  animation: pulseDot 2s ease-in-out infinite;
}
.hero-title {
  font-size: 27px; font-weight: 800;
  color: var(--text-primary); letter-spacing: -0.035em; line-height: 1.15;
  margin-bottom: 8px;
}
.hero-title-accent {
  background: linear-gradient(90deg, var(--indigo), var(--violet));
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  background-clip: text;
}
.hero-sub {
  font-size: 14px; color: var(--text-secondary); line-height: 1.65;
  max-width: 540px; font-weight: 400;
}
.hero-stats {
  display: flex; gap: 2.25rem; margin-top: 1.4rem; flex-wrap: wrap;
}
.hero-stat { display: flex; flex-direction: column; gap: 3px; }
.hero-stat-val {
  font-size: 22px; font-weight: 800;
  color: var(--text-primary); font-family: var(--font-mono);
  letter-spacing: -0.04em;
}
.hero-stat-lbl { font-size: 11px; color: var(--text-muted); font-weight: 500; }
.hero-divider {
  width: 1px; background: var(--border-subtle); align-self: stretch; margin: 4px 0;
}

/* ── KPI CARDS ───────────────────────────────────────────────────────────────── */
.kpi-card {
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle); border-radius: var(--radius);
  padding: 1.5rem;
  backdrop-filter: var(--blur); -webkit-backdrop-filter: var(--blur);
  box-shadow: var(--shadow-card);
  transition: transform 0.3s var(--ease), box-shadow 0.3s var(--ease), border-color 0.3s;
  position: relative; overflow: hidden;
  animation: fadeUp 0.55s var(--ease) both;
}
.kpi-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-lift);
  border-color: var(--border-strong);
}
/* Accent top line revealed on hover */
.kpi-card::after {
  content: '';
  position: absolute; top: 0; left: 0; right: 0; height: 2px;
  opacity: 0; transition: opacity 0.3s var(--ease);
}
.kpi-card:hover::after { opacity: 1; }
.kpi-card.c-indigo::after { background: linear-gradient(90deg, transparent, var(--indigo), transparent); }
.kpi-card.c-rose::after   { background: linear-gradient(90deg, transparent, var(--rose), transparent); }
.kpi-card.c-jade::after   { background: linear-gradient(90deg, transparent, var(--jade), transparent); }
.kpi-card.c-amber::after  { background: linear-gradient(90deg, transparent, var(--amber), transparent); }

.kpi-top { display:flex; align-items:flex-start; justify-content:space-between; margin-bottom:1rem; }
.kpi-label {
  font-size: 11.5px; font-weight: 500; color: var(--text-muted);
  letter-spacing: 0.05em; text-transform: uppercase;
}
.kpi-icon-box {
  width: 36px; height: 36px; border-radius: 10px;
  display: flex; align-items: center; justify-content: center;
  font-size: 17px; flex-shrink: 0;
}
.kpi-icon-box.c-indigo { background: var(--indigo-dim); }
.kpi-icon-box.c-rose   { background: var(--rose-dim); }
.kpi-icon-box.c-jade   { background: var(--jade-dim); }
.kpi-icon-box.c-amber  { background: var(--amber-dim); }

.kpi-val {
  font-size: 32px; font-weight: 800;
  color: var(--text-primary); font-family: var(--font-mono);
  letter-spacing: -0.05em; line-height: 1; margin-bottom: 7px;
}
.kpi-delta {
  font-size: 12px; font-weight: 600;
  display: flex; align-items: center; gap: 3px;
}
.kpi-delta.up   { color: var(--jade); }
.kpi-delta.down { color: var(--rose); }
.kpi-delta.warn { color: var(--amber); }

/* ── RISK CARD PULSE (Signature element) ─────────────────────────────────────── */
.kpi-card.risk-pulse { animation: fadeUp 0.55s var(--ease) both, riskGlow 4.5s ease-in-out infinite; }
.pulse-ring {
  position: absolute; bottom: 1.1rem; right: 1.1rem;
  width: 52px; height: 52px; pointer-events: none;
}
.pr-core {
  position: absolute; inset: 10px;
  border-radius: 50%; background: var(--rose-dim);
  display: flex; align-items: center; justify-content: center;
  font-size: 14px;
}
.pr-ring1 {
  position: absolute; inset: 0; border-radius: 50%;
  border: 1.5px solid rgba(251,113,133,0.5);
}
.pr-ring2 {
  position: absolute; inset: -10px; border-radius: 50%;
  border: 1px solid rgba(251,113,133,0.3);
  animation: expandRing 2.8s ease-out infinite;
}
.pr-ring3 {
  position: absolute; inset: -22px; border-radius: 50%;
  border: 1px solid rgba(251,113,133,0.18);
  animation: expandRing 2.8s ease-out 0.6s infinite;
}

/* ── SECTION HEADER ──────────────────────────────────────────────────────────── */
.sec-hdr {
  display: flex; align-items: flex-start; justify-content: space-between;
  margin-bottom: 1rem;
}
.sec-title { font-size: 15px; font-weight: 700; color: var(--text-primary); letter-spacing: -0.02em; }
.sec-sub   { font-size: 12px; color: var(--text-muted); margin-top: 2px; }
.sec-action {
  font-size: 12px; font-weight: 600; color: var(--indigo); cursor: pointer;
  padding: 5px 12px; border: 1px solid var(--indigo-dim); border-radius: 100px;
  transition: all 0.2s var(--ease); flex-shrink: 0; margin-top: 2px;
}
.sec-action:hover { background: var(--indigo-dim); }

/* ── CHART CARDS ─────────────────────────────────────────────────────────────── */
.chart-card {
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle); border-radius: var(--radius);
  padding: 1.5rem;
  backdrop-filter: var(--blur); -webkit-backdrop-filter: var(--blur);
  box-shadow: var(--shadow-card);
  animation: fadeUp 0.55s var(--ease) 0.1s both;
  transition: border-color 0.3s;
  height: 100%;
}
.chart-card:hover { border-color: var(--border-strong); }

/* ── ACTIVITY FEED ───────────────────────────────────────────────────────────── */
.activity-card {
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle); border-radius: var(--radius);
  padding: 1.5rem;
  backdrop-filter: var(--blur); -webkit-backdrop-filter: var(--blur);
  box-shadow: var(--shadow-card);
  animation: fadeUp 0.55s var(--ease) 0.2s both;
}
.act-item {
  display: flex; align-items: flex-start; gap: 12px;
  padding: 0.7rem 0; border-bottom: 1px solid var(--border-subtle);
  transition: background 0.15s, padding 0.15s;
  border-radius: 0;
}
.act-item:last-child { border-bottom: none; padding-bottom: 0; }
.act-item:first-child { padding-top: 0; }
.act-item:hover {
  background: var(--bg-hover);
  padding-left: 0.6rem; padding-right: 0.6rem;
  margin: 0 -0.6rem; border-radius: var(--radius-sm);
}
.act-dot {
  width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; margin-top: 5px;
}
.act-dot.indigo  { background: var(--indigo); }
.act-dot.rose    { background: var(--rose);   }
.act-dot.jade    { background: var(--jade);   }
.act-dot.amber   { background: var(--amber);  }
.act-dot.violet  { background: var(--violet); }
.act-body { flex: 1; min-width: 0; }
.act-text { font-size: 13px; color: var(--text-secondary); line-height: 1.55; }
.act-text b { color: var(--text-primary); font-weight: 600; }
.act-time { font-size: 11px; color: var(--text-muted); font-family: var(--font-mono); margin-top: 2px; }

/* ── TABLE CARD ──────────────────────────────────────────────────────────────── */
.table-card {
  background: var(--bg-surface);
  border: 1px solid var(--border-subtle); border-radius: var(--radius);
  overflow: hidden; box-shadow: var(--shadow-card);
  backdrop-filter: var(--blur); -webkit-backdrop-filter: var(--blur);
  animation: fadeUp 0.55s var(--ease) 0.3s both;
}
.table-top {
  display: flex; align-items: center; justify-content: space-between;
  padding: 1.25rem 1.5rem; border-bottom: 1px solid var(--border-subtle);
}
.stDataFrame { border: none !important; }
.stDataFrame > div { border-radius: 0 !important; border: none !important; }

/* ── DIVIDER ─────────────────────────────────────────────────────────────────── */
.divider {
  height: 1px;
  background: linear-gradient(90deg, transparent, var(--border-strong), transparent);
  margin: 1.75rem 0;
}

/* ── INFO CHIP ───────────────────────────────────────────────────────────────── */
.chip {
  display: inline-flex; align-items: center; gap: 5px;
  padding: 3px 9px;
  background: var(--bg-surface); border: 1px solid var(--border-subtle);
  border-radius: 100px; font-size: 11px; color: var(--text-secondary); font-weight: 500;
}

/* ── ANALYTICS PAGE ──────────────────────────────────────────────────────────── */
.stat-row {
  display: flex; gap: 1rem; margin-bottom: 1.5rem; flex-wrap: wrap;
}
.stat-pill {
  flex: 1; min-width: 140px;
  background: var(--bg-surface); border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm); padding: 1rem 1.25rem;
  animation: fadeUp 0.4s var(--ease) both;
}
.stat-pill-val {
  font-size: 22px; font-weight: 800; font-family: var(--font-mono);
  color: var(--text-primary); letter-spacing: -0.04em;
}
.stat-pill-lbl { font-size: 11px; color: var(--text-muted); font-weight: 500; margin-top: 3px; }

/* ── PAGE PLACEHOLDER ────────────────────────────────────────────────────────── */
.page-placeholder {
  background: var(--bg-surface); border: 1px solid var(--border-subtle);
  border-radius: var(--radius-lg); padding: 4rem 2rem; text-align: center;
  animation: fadeUp 0.5s var(--ease) both;
}
.placeholder-icon { font-size: 48px; margin-bottom: 1rem; }
.placeholder-title { font-size: 20px; font-weight: 700; color: var(--text-primary); margin-bottom: 8px; }
.placeholder-sub   { font-size: 14px; color: var(--text-muted); }

/* ── SETTINGS CARD ───────────────────────────────────────────────────────────── */
.settings-section {
  background: var(--bg-surface); border: 1px solid var(--border-subtle);
  border-radius: var(--radius); padding: 1.5rem; margin-bottom: 1rem;
  animation: fadeUp 0.4s var(--ease) both;
}
.settings-row {
  display: flex; align-items: center; justify-content: space-between;
  padding: 0.75rem 0; border-bottom: 1px solid var(--border-subtle);
}
.settings-row:last-child { border-bottom: none; padding-bottom: 0; }
.settings-row:first-child { padding-top: 0; }
.settings-label { font-size: 13px; font-weight: 500; color: var(--text-secondary); }
.settings-value { font-size: 13px; color: var(--text-muted); font-family: var(--font-mono); }

/* ── FOOTER ──────────────────────────────────────────────────────────────────── */
.footer {
  margin-top: 3.5rem; padding: 1.25rem 0;
  border-top: 1px solid var(--border-subtle);
  display: flex; align-items: center; justify-content: space-between;
  flex-wrap: wrap; gap: 0.75rem;
}
.footer-l { font-size: 12px; color: var(--text-muted); }
.footer-r { display: flex; gap: 1.5rem; }
.footer-link { font-size: 12px; color: var(--text-muted); cursor: pointer; transition: color 0.2s; }
.footer-link:hover { color: var(--indigo); }

/* ── STREAMLIT WIDGET TWEAKS ─────────────────────────────────────────────────── */
[data-testid="stMetric"] {
  background: none !important; border: none !important; padding: 0 !important;
}
.stButton > button {
  background: var(--indigo-dim) !important; color: var(--indigo) !important;
  border: 1px solid rgba(129,140,248,0.28) !important;
  border-radius: var(--radius-sm) !important;
  font-family: var(--font) !important; font-weight: 600 !important;
  font-size: 13px !important; padding: 0.5rem 1.25rem !important;
  transition: all 0.2s var(--ease) !important;
}
.stButton > button:hover {
  background: rgba(129,140,248,0.22) !important;
  border-color: var(--indigo) !important;
  transform: translateY(-1px) !important;
}
[data-testid="stSelectbox"] > div > div,
[data-testid="stTextInput"] > div > div > input {
  background: var(--bg-surface) !important;
  border: 1px solid var(--border-subtle) !important;
  border-radius: var(--radius-sm) !important;
  color: var(--text-primary) !important;
  font-family: var(--font) !important;
}
.stTabs [data-baseweb="tab-list"] {
  gap: 4px; background: transparent;
  border-bottom: 1px solid var(--border-subtle);
}
.stTabs [data-baseweb="tab"] {
  background: transparent; border: none;
  color: var(--text-muted); font-size: 13px; font-weight: 500;
  padding: 0.5rem 1rem;
}
.stTabs [aria-selected="true"] {
  background: var(--indigo-dim) !important;
  color: var(--indigo) !important;
  border-bottom: 2px solid var(--indigo) !important;
  border-radius: var(--radius-sm) var(--radius-sm) 0 0 !important;
}

/* ── KEYFRAMES ───────────────────────────────────────────────────────────────── */
@keyframes fadeUp {
  from { opacity: 0; transform: translateY(18px); }
  to   { opacity: 1; transform: translateY(0); }
}
@keyframes floatOrb1 {
  0%,100% { transform: translate(0,0) scale(1); }
  33%     { transform: translate(4vw, 3vh) scale(1.06); }
  66%     { transform: translate(-3vw, 5vh) scale(0.96); }
}
@keyframes floatOrb2 {
  0%,100% { transform: translate(0,0) scale(1); }
  40%     { transform: translate(-5vw, -4vh) scale(1.09); }
  75%     { transform: translate(3vw, -2vh) scale(0.94); }
}
@keyframes floatOrb3 {
  0%,100% { transform: translate(0,0); }
  50%     { transform: translate(-2vw, 4vh); }
}
@keyframes pulseDot {
  0%,100% { opacity: 1; transform: scale(1); }
  50%     { opacity: 0.4; transform: scale(0.75); }
}
@keyframes expandRing {
  0%   { transform: scale(0.7); opacity: 0.9; }
  100% { transform: scale(1.8); opacity: 0; }
}
@keyframes riskGlow {
  0%,100% { box-shadow: var(--shadow-card); }
  50%     { box-shadow: var(--shadow-card), 0 0 24px rgba(251,113,133,0.14); }
}

/* ── RESPONSIVE ──────────────────────────────────────────────────────────────── */
@media (max-width: 768px) {
  .hero-stats { gap: 1.25rem; }
  .top-navbar { flex-direction: column; align-items: flex-start; gap: 0.75rem; }
  .nav-right  { width: 100%; overflow-x: auto; }
  .footer     { flex-direction: column; }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    transition-duration: 0.01ms !important;
  }
}
</style>
"""


# ─── INJECT CSS ────────────────────────────────────────────────────────────────

def inject_css():
    st.markdown(PREMIUM_CSS, unsafe_allow_html=True)
    # Third orb as a DOM element (can't do 3 pseudo-elements in CSS)
    st.markdown('<div class="orb-rose"></div>', unsafe_allow_html=True)


# ─── SIDEBAR ──────────────────────────────────────────────────────────────────

def render_sidebar() -> str:
    try:
        from streamlit_option_menu import option_menu
    except ImportError:
        st.sidebar.warning("Run: pip install streamlit-option-menu")
        return "Dashboard"

    with st.sidebar:
        st.markdown(
            """
            <div class="sb-brand">
              <div class="sb-brand-row">
                <div class="sb-icon">🔮</div>
                <div>
                  <div class="sb-name">ChurnSense AI</div>
                  <div class="sb-tag">Predict · Retain · Grow</div>
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="sb-profile">
              <div class="sb-avatar">A</div>
              <div>
                <div class="sb-pname">Alex Morgan</div>
                <div class="sb-prole">Admin · Analytics Lead</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown('<div class="sb-nav-label">Main Navigation</div>', unsafe_allow_html=True)

        selected = option_menu(
            menu_title=None,
            options=["Dashboard", "Analytics", "Projects", "Customers", "Settings"],
            icons=[
                "grid-3x3-gap-fill",
                "bar-chart-line-fill",
                "kanban-fill",
                "people-fill",
                "gear-fill",
            ],
            default_index=0,
            styles={
                "container": {
                    "padding": "0 1rem 0.5rem",
                    "background-color": "transparent",
                },
                "icon": {"color": "#475569", "font-size": "14px"},
                "nav-link": {
                    "font-size": "13.5px",
                    "font-weight": "500",
                    "color": "#94A3B8",
                    "border-radius": "10px",
                    "padding": "10px 16px",
                    "font-family": "Inter, sans-serif",
                },
                "nav-link-selected": {
                    "background-color": "rgba(129,140,248,0.12)",
                    "color": "#818CF8",
                    "font-weight": "600",
                },
            },
        )

        # Spacer push bottom
        for _ in range(6):
            st.markdown("&nbsp;", unsafe_allow_html=True)

        st.markdown(
            """
            <div class="sb-bottom">
              ChurnSense AI&nbsp;v2.1.0 &nbsp;·&nbsp;
              <span style="color:#34D399;">● Live</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    return selected


# ─── NAVBAR ───────────────────────────────────────────────────────────────────

def render_navbar(page: str):
    h = datetime.now().hour
    greeting = "Good morning" if h < 12 else "Good afternoon" if h < 17 else "Good evening"
    date_str = datetime.now().strftime("%A, %B %d · %Y")

    st.markdown(
        f"""
        <div class="top-navbar">
          <div class="nav-left">
            <div class="nav-greeting">{greeting}, Alex 👋</div>
            <div class="nav-crumb">{date_str} &nbsp;·&nbsp; {page}</div>
          </div>
          <div class="nav-right">
            <div class="nav-search">
              <span>🔍</span>
              <span>Search anything...</span>
              <span class="nav-kbd">⌘K</span>
            </div>
            <div class="nav-btn">📋</div>
            <div class="nav-btn">
              🔔
              <div class="notif-dot"></div>
            </div>
            <div class="nav-avatar" title="Alex Morgan">A</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ─── HERO ─────────────────────────────────────────────────────────────────────

def render_hero(total: int, mrr: float, high_risk: int):
    st.markdown(
        f"""
        <div class="hero">
          <div class="hero-badge">
            <div class="hero-badge-dot"></div>
            All systems operational
          </div>
          <div class="hero-title">
            Customer Retention&nbsp;
            <span class="hero-title-accent">Intelligence Hub</span>
          </div>
          <div class="hero-sub">
            Real-time churn risk signals, revenue telemetry, and AI-powered retention playbooks —
            everything a retention team needs, in one operational view.
          </div>
          <div class="hero-stats">
            <div class="hero-stat">
              <div class="hero-stat-val">{total:,}</div>
              <div class="hero-stat-lbl">Active Subscribers</div>
            </div>
            <div class="hero-divider"></div>
            <div class="hero-stat">
              <div class="hero-stat-val">${mrr:,.0f}</div>
              <div class="hero-stat-lbl">Monthly Revenue</div>
            </div>
            <div class="hero-divider"></div>
            <div class="hero-stat">
              <div class="hero-stat-val">{high_risk}</div>
              <div class="hero-stat-lbl">At-Risk Accounts</div>
            </div>
            <div class="hero-divider"></div>
            <div class="hero-stat">
              <div class="hero-stat-val">81.4%</div>
              <div class="hero-stat-lbl">Model Accuracy</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ─── KPI CARDS ────────────────────────────────────────────────────────────────

def render_kpis(total: int, mrr: float, high_risk: int, accuracy: float):
    c1, c2, c3, c4 = st.columns(4, gap="medium")
    risk_mrr = mrr * 0.148
    churn_pct = (high_risk / max(total, 1)) * 0.28

    with c1:
        st.markdown(
            f"""
            <div class="kpi-card c-indigo">
              <div class="kpi-top">
                <div class="kpi-label">Total Subscribers</div>
                <div class="kpi-icon-box c-indigo">👥</div>
              </div>
              <div class="kpi-val">{total:,}</div>
              <div class="kpi-delta up">↑ +12.4% vs last month</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c2:
        st.markdown(
            f"""
            <div class="kpi-card c-rose risk-pulse">
              <div class="kpi-top">
                <div class="kpi-label">Revenue at Risk</div>
                <div class="kpi-icon-box c-rose">⚡</div>
              </div>
              <div class="kpi-val">${risk_mrr:,.0f}</div>
              <div class="kpi-delta down">↓ High-risk MRR exposure</div>
              <div class="pulse-ring">
                <div class="pr-core">⚠</div>
                <div class="pr-ring1"></div>
                <div class="pr-ring2"></div>
                <div class="pr-ring3"></div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c3:
        st.markdown(
            f"""
            <div class="kpi-card c-amber">
              <div class="kpi-top">
                <div class="kpi-label">Est. Churn Rate</div>
                <div class="kpi-icon-box c-amber">📉</div>
              </div>
              <div class="kpi-val">{churn_pct:.1%}</div>
              <div class="kpi-delta warn">↑ +0.4pp vs Q2 baseline</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c4:
        st.markdown(
            f"""
            <div class="kpi-card c-jade">
              <div class="kpi-top">
                <div class="kpi-label">Model Accuracy</div>
                <div class="kpi-icon-box c-jade">🎯</div>
              </div>
              <div class="kpi-val">{accuracy:.1%}</div>
              <div class="kpi-delta up">↑ Champion model active</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ─── CHARTS ───────────────────────────────────────────────────────────────────

CHART_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter", color="#94A3B8", size=11),
    hoverlabel=dict(
        bgcolor="#1A1D27",
        font=dict(color="#F1F5F9", size=12, family="Inter"),
        bordercolor="rgba(255,255,255,0.1)",
    ),
    margin=dict(t=8, b=8, l=0, r=0),
)


def render_charts(mrr: float, df_cust: pd.DataFrame):
    col1, col2 = st.columns([3, 2], gap="medium")

    # ── MRR Area Chart ────────────────────────────────────────────────────────
    with col1:
        months, vals = mrr_trend(mrr)
        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=months, y=vals,
                mode="lines",
                fill="tozeroy",
                line=dict(color="#818CF8", width=2.5, shape="spline"),
                fillcolor="rgba(129,140,248,0.1)",
                hovertemplate="<b>%{x}</b><br>MRR: $%{y:,.0f}<extra></extra>",
                name="MRR",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=[months[-1]], y=[vals[-1]],
                mode="markers",
                marker=dict(color="#818CF8", size=10, line=dict(color="white", width=2)),
                showlegend=False,
                hoverinfo="skip",
            )
        )
        fig.update_layout(
            **CHART_LAYOUT,
            height=230,
            showlegend=False,
            hovermode="x unified",
            xaxis=dict(
                gridcolor="rgba(255,255,255,0.04)",
                linecolor="rgba(255,255,255,0.06)",
                tickcolor="rgba(0,0,0,0)",
                tickfont=dict(color="#475569", size=11),
                showgrid=False,
            ),
            yaxis=dict(
                gridcolor="rgba(255,255,255,0.04)",
                linecolor="rgba(0,0,0,0)",
                tickfont=dict(color="#475569", size=11),
                tickprefix="$",
                tickformat=",.0f",
            ),
        )

        st.markdown(
            """
            <div class="chart-card">
              <div class="sec-hdr">
                <div>
                  <div class="sec-title">Monthly Recurring Revenue</div>
                  <div class="sec-sub">7-month rolling trend · Current period</div>
                </div>
                <span class="chip">📈 +28% YTD</span>
              </div>
            """,
            unsafe_allow_html=True,
        )
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    # ── Segment Donut ─────────────────────────────────────────────────────────
    with col2:
        if not df_cust.empty and "segment" in df_cust.columns:
            seg = df_cust["segment"].value_counts()
            labels, values = seg.index.tolist(), seg.values.tolist()
        else:
            labels = ["Standard", "Premium", "New", "VIP", "Dormant"]
            values = [420, 210, 165, 85, 120]

        fig2 = go.Figure(
            go.Pie(
                labels=labels,
                values=values,
                hole=0.62,
                marker=dict(
                    colors=["#818CF8", "#34D399", "#A78BFA", "#FBBF24", "#FB7185"],
                    line=dict(color="rgba(0,0,0,0)", width=0),
                ),
                textfont=dict(family="Inter", size=11, color="#F1F5F9"),
                hovertemplate="<b>%{label}</b><br>%{value} accounts · %{percent}<extra></extra>",
            )
        )
        fig2.update_layout(
            **CHART_LAYOUT,
            height=230,
            legend=dict(
                bgcolor="rgba(0,0,0,0)",
                font=dict(color="#94A3B8", size=11),
                orientation="v",
                x=1.0, y=0.5, xanchor="left",
            ),
        )

        st.markdown(
            """
            <div class="chart-card">
              <div class="sec-hdr">
                <div>
                  <div class="sec-title">Segment Distribution</div>
                  <div class="sec-sub">Active subscriber tiers</div>
                </div>
              </div>
            """,
            unsafe_allow_html=True,
        )
        st.plotly_chart(fig2, width="stretch", config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)


# ─── ACTIVITY FEED ────────────────────────────────────────────────────────────

ACTIVITIES = [
    ("indigo",  "Model retrained",     "Champion updated to <b>Random Forest v2.3</b> · F1-score 85.2% · AUC 0.91",      "2 min ago"),
    ("rose",    "High-risk alert",     "<b>CS-10847</b> flagged · Churn probability 91.4% — immediate outreach needed",  "14 min ago"),
    ("jade",    "Retention win",       "<b>CS-10221</b> accepted contract renewal · $94.50/mo locked for 12 months",      "38 min ago"),
    ("amber",   "Batch processed",     "847 customers scored · 23 new High Risk accounts identified this run",             "1 hr ago"),
    ("violet",  "Campaign launched",   "<b>Q3 Fiber Upgrade</b> campaign activated · targeting 164 DSL subscribers",      "2 hr ago"),
    ("jade",    "Report compiled",     "Executive PDF delivered to 4 stakeholders via distribution list",                  "3 hr ago"),
]


def render_activity():
    rows = "".join(
        f"""
        <div class="act-item">
          <div class="act-dot {color}"></div>
          <div class="act-body">
            <div class="act-text"><b>{title}</b> — {body}</div>
            <div class="act-time">{time}</div>
          </div>
        </div>
        """
        for color, title, body, time in ACTIVITIES
    )
    st.markdown(
        f"""
        <div class="activity-card">
          <div class="sec-hdr">
            <div>
              <div class="sec-title">Recent Activity</div>
              <div class="sec-sub">Live event stream across all modules</div>
            </div>
            <span class="sec-action">View all →</span>
          </div>
          {rows}
        </div>
        """,
        unsafe_allow_html=True,
    )


# ─── DATA TABLE ───────────────────────────────────────────────────────────────

def render_table(df_cust: pd.DataFrame):
    st.markdown(
        """
        <div class="table-card">
          <div class="table-top">
            <div>
              <div class="sec-title">Customer Risk Register</div>
              <div class="sec-sub">Top accounts requiring immediate attention</div>
            </div>
            <span class="sec-action">Export ↓</span>
          </div>
        """,
        unsafe_allow_html=True,
    )

    if not df_cust.empty:
        cols_want = ["customer_id", "segment", "contrato", "fatura_mensal", "tempo_de_servico", "health_score"]
        present = [c for c in cols_want if c in df_cust.columns]
        df_show = df_cust[present].head(8).copy()
        df_show = df_show.rename(
            columns={
                "customer_id": "Customer ID",
                "segment": "Segment",
                "contrato": "Contract",
                "fatura_mensal": "MRR ($)",
                "tempo_de_servico": "Tenure (Mo)",
                "health_score": "Health",
            }
        )
        if "MRR ($)" in df_show.columns:
            df_show["MRR ($)"] = df_show["MRR ($)"].round(2)
        if "Health" in df_show.columns:
            df_show["Health"] = df_show["Health"].round(1)
    else:
        rng = np.random.default_rng(42)
        n = 8
        df_show = pd.DataFrame(
            {
                "Customer ID": [f"CS-{10000+i}" for i in range(n)],
                "Segment": rng.choice(["VIP", "Premium", "Standard", "New"], n),
                "Contract": rng.choice(["Mensal", "1 Ano", "2 Anos"], n),
                "MRR ($)": rng.uniform(40, 120, n).round(2),
                "Tenure (Mo)": rng.integers(1, 72, n),
                "Health": rng.uniform(20, 95, n).round(1),
            }
        )

    col_config = {}
    if "Health" in df_show.columns:
        col_config["Health"] = st.column_config.ProgressColumn(
            "Health Score", min_value=0, max_value=100, format="%.1f"
        )
    if "MRR ($)" in df_show.columns:
        col_config["MRR ($)"] = st.column_config.NumberColumn("MRR ($)", format="$%.2f")

    st.dataframe(df_show, width="stretch", hide_index=True, column_config=col_config)
    st.markdown("</div>", unsafe_allow_html=True)


# ─── FOOTER ───────────────────────────────────────────────────────────────────

def render_footer():
    year = datetime.now().year
    st.markdown(
        f"""
        <div class="footer">
          <div class="footer-l">
            <b style="color:#94A3B8;">ChurnSense AI</b> &nbsp;·&nbsp; v2.1.0 &nbsp;·&nbsp;
            © {year} All rights reserved &nbsp;·&nbsp;
            <span style="color:#34D399;">● All systems operational</span>
          </div>
          <div class="footer-r">
            <span class="footer-link">Docs</span>
            <span class="footer-link">API</span>
            <span class="footer-link">Privacy</span>
            <span class="footer-link">Support</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ─── PAGES ────────────────────────────────────────────────────────────────────

def page_dashboard(df_cust: pd.DataFrame, df_pred: pd.DataFrame):
    total, mrr, high_risk, accuracy = compute_kpis(df_cust, df_pred)

    render_navbar("Dashboard")
    render_hero(total, mrr, high_risk)
    render_kpis(total, mrr, high_risk, accuracy)
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    render_charts(mrr, df_cust)
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    col_act, col_tbl = st.columns([1, 2], gap="medium")
    with col_act:
        render_activity()
    with col_tbl:
        render_table(df_cust)

    render_footer()


def page_analytics(df_cust: pd.DataFrame, df_pred: pd.DataFrame):
    render_navbar("Analytics")

    _, mrr, high_risk, _ = compute_kpis(df_cust, df_pred)
    churn_rate = (high_risk / max(len(df_cust) if not df_cust.empty else 1000, 1)) * 0.28
    ltv = (mrr / max(len(df_cust) if not df_cust.empty else 1000, 1)) / max(churn_rate, 0.01)

    # Stat row
    stats = [
        ("MRR", f"${mrr:,.0f}"),
        ("ARR", f"${mrr*12:,.0f}"),
        ("ARPU", f"${mrr/max(len(df_cust) if not df_cust.empty else 1000,1):.2f}"),
        ("Avg LTV", f"${ltv:,.0f}"),
        ("Churn Rate", f"{churn_rate:.2%}"),
        ("Retention", f"{1-churn_rate:.2%}"),
    ]
    pills_html = "".join(
        f"""
        <div class="stat-pill">
          <div class="stat-pill-val">{val}</div>
          <div class="stat-pill-lbl">{label}</div>
        </div>
        """
        for label, val in stats
    )
    st.markdown(f'<div class="stat-row">{pills_html}</div>', unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["📈 Revenue Trends", "📊 Risk Distribution", "🗺️ Cohort Analysis"])

    with tab1:
        months, vals = mrr_trend(mrr)
        # Add an MoM growth secondary axis
        growth = [0.0] + [(vals[i] - vals[i - 1]) / vals[i - 1] * 100 for i in range(1, len(vals))]
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=months, y=vals, name="MRR",
            marker=dict(
                color=[f"rgba(129,140,248,{0.4 + 0.1*i})" for i in range(len(months))],
                cornerradius=6,
            ),
            hovertemplate="<b>%{x}</b><br>MRR: $%{y:,.0f}<extra></extra>",
        ))
        fig.add_trace(go.Scatter(
            x=months, y=growth, name="MoM Growth %",
            yaxis="y2", mode="lines+markers",
            line=dict(color="#34D399", width=2, dash="dot"),
            marker=dict(size=6, color="#34D399"),
            hovertemplate="%{y:.1f}% MoM<extra></extra>",
        ))
        fig.update_layout(
            **CHART_LAYOUT,
            height=340,
            barmode="group",
            yaxis=dict(gridcolor="rgba(255,255,255,0.04)", tickprefix="$", tickformat=",.0f", tickfont=dict(color="#475569")),
            yaxis2=dict(overlaying="y", side="right", showgrid=False, ticksuffix="%", tickfont=dict(color="#34D399", size=11)),
            legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#94A3B8")),
            hovermode="x unified",
        )
        st.markdown('<div class="chart-card" style="padding-bottom:1rem;">', unsafe_allow_html=True)
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    with tab2:
        # Churn risk histogram (synthetic)
        rng = np.random.default_rng(99)
        probs = np.concatenate([
            rng.beta(2, 8, 600),   # mostly low risk
            rng.beta(6, 4, 250),   # medium risk
            rng.beta(8, 2, 150),   # high risk
        ])
        fig3 = go.Figure(go.Histogram(
            x=probs, nbinsx=40,
            marker=dict(
                color=probs,
                colorscale=[[0, "#34D399"], [0.5, "#FBBF24"], [1, "#FB7185"]],
                cmin=0, cmax=1,
                line=dict(color="rgba(0,0,0,0)", width=0),
            ),
            hovertemplate="Risk range: %{x:.2f}<br>Customers: %{y}<extra></extra>",
        ))
        fig3.update_layout(
            **CHART_LAYOUT,
            height=320,
            xaxis=dict(
                title="Churn Probability Score",
                gridcolor="rgba(255,255,255,0.04)",
                tickfont=dict(color="#475569"),
                titlefont=dict(color="#94A3B8"),
            ),
            yaxis=dict(
                title="Number of Customers",
                gridcolor="rgba(255,255,255,0.04)",
                tickfont=dict(color="#475569"),
                titlefont=dict(color="#94A3B8"),
            ),
            bargap=0.04,
        )
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        st.markdown(
            """
            <div class="sec-hdr">
              <div>
                <div class="sec-title">Churn Probability Distribution</div>
                <div class="sec-sub">Score spread across 1,000 simulated subscribers</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.plotly_chart(fig3, width="stretch", config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    with tab3:
        # Cohort heatmap (synthetic)
        cohorts = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
        periods = ["M0", "M1", "M2", "M3", "M4", "M5"]
        rng2 = np.random.default_rng(7)
        data = np.array([[
            max(0, 100 - (j * rng2.uniform(4, 10)) - (i * 2))
            for j in range(len(periods))]
            for i in range(len(cohorts))
        ])
        fig4 = go.Figure(go.Heatmap(
            z=data, x=periods, y=cohorts,
            colorscale=[[0, "#FB7185"], [0.5, "#FBBF24"], [1, "#34D399"]],
            text=[[f"{v:.0f}%" for v in row] for row in data],
            texttemplate="%{text}", textfont=dict(size=11, color="white"),
            hovertemplate="Cohort: %{y}<br>Period: %{x}<br>Retention: %{z:.1f}%<extra></extra>",
            zmin=50, zmax=100,
        ))
        fig4.update_layout(
            **CHART_LAYOUT,
            height=300,
            xaxis=dict(tickfont=dict(color="#475569")),
            yaxis=dict(tickfont=dict(color="#475569")),
        )
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        st.markdown(
            """
            <div class="sec-hdr">
              <div>
                <div class="sec-title">Retention Cohort Heatmap</div>
                <div class="sec-sub">% of cohort retained per subsequent month</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.plotly_chart(fig4, width="stretch", config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    render_footer()


def page_projects():
    render_navbar("Projects")

    projects = [
        ("Q3 Fiber Upgrade Campaign", "Active", "#34D399", "164 targets · 38% contacted · 12 conversions", "82%"),
        ("VIP Executive Outreach", "Active", "#34D399", "28 targets · 21 contacted · 9 meetings booked", "91%"),
        ("Contract Renewal Drive", "Paused", "#FBBF24", "312 targets · 87 contacted · 34 renewals", "61%"),
        ("DSL Exit Prevention", "Planned", "#94A3B8", "220 targets · Campaign start: Aug 1", "—"),
    ]

    st.markdown(
        """
        <div class="sec-hdr" style="margin-bottom:1.25rem;">
          <div>
            <div class="sec-title" style="font-size:18px;">Retention Projects</div>
            <div class="sec-sub">Active campaigns and their live conversion progress</div>
          </div>
          <span class="sec-action">+ New Project</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    for name, status, color, detail, rate in projects:
        st.markdown(
            f"""
            <div class="chart-card" style="margin-bottom:1rem; padding:1.25rem 1.5rem;">
              <div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:0.75rem;">
                <div>
                  <div style="font-size:15px; font-weight:700; color:var(--text-primary); letter-spacing:-0.02em;">{name}</div>
                  <div style="font-size:12px; color:var(--text-muted); margin-top:3px;">{detail}</div>
                </div>
                <div style="display:flex; align-items:center; gap:1rem;">
                  <div style="font-size:22px; font-weight:800; font-family:var(--font-mono); color:{color};">{rate}</div>
                  <div style="
                    font-size:11px; font-weight:600; padding:4px 10px; border-radius:100px;
                    background:{color}22; color:{color}; border:1px solid {color}44;
                  ">{status}</div>
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    render_footer()


def page_customers(df_cust: pd.DataFrame):
    render_navbar("Customers")

    search_col, seg_col = st.columns([3, 1])
    with search_col:
        query = st.text_input("", placeholder="🔍  Search by Customer ID, contract type, or payment method...")
    with seg_col:
        seg_filter = st.selectbox("Segment", ["All", "VIP", "Premium", "Standard", "New", "Dormant"])

    if not df_cust.empty:
        df_view = df_cust.copy()
        if query:
            mask = (
                df_view["customer_id"].str.contains(query, case=False, na=False)
                | df_view["contrato"].str.contains(query, case=False, na=False)
                | df_view["metodo_pagamento"].str.contains(query, case=False, na=False)
            )
            df_view = df_view[mask]
        if seg_filter != "All" and "segment" in df_view.columns:
            df_view = df_view[df_view["segment"] == seg_filter]

        show_cols = {
            "customer_id": "Customer ID",
            "segment": "Segment",
            "contrato": "Contract",
            "fatura_mensal": "MRR ($)",
            "tempo_de_servico": "Tenure (Mo)",
            "health_score": "Health",
            "metodo_pagamento": "Payment Method",
        }
        present = [c for c in show_cols if c in df_view.columns]
        df_display = df_view[present].rename(columns=show_cols).head(50)

        st.markdown(
            f"""
            <div class="table-card">
              <div class="table-top">
                <div>
                  <div class="sec-title">Customer Directory</div>
                  <div class="sec-sub">{len(df_display)} accounts shown · Filter active</div>
                </div>
                <span class="sec-action">Export ↓</span>
              </div>
            """,
            unsafe_allow_html=True,
        )

        col_config = {}
        if "Health" in df_display.columns:
            col_config["Health"] = st.column_config.ProgressColumn("Health", min_value=0, max_value=100, format="%.0f")
        if "MRR ($)" in df_display.columns:
            col_config["MRR ($)"] = st.column_config.NumberColumn("MRR ($)", format="$%.2f")

        st.dataframe(df_display, width="stretch", hide_index=True, column_config=col_config)
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.markdown(
            """
            <div class="page-placeholder">
              <div class="placeholder-icon">👥</div>
              <div class="placeholder-title">No customer data yet</div>
              <div class="placeholder-sub">Run the app.py to initialize the database and seed customer records.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    render_footer()


def page_settings():
    render_navbar("Settings")

    col1, col2 = st.columns(2, gap="medium")

    with col1:
        st.markdown(
            """
            <div class="settings-section">
              <div class="sec-title" style="margin-bottom:1rem;">🎛️ Model Configuration</div>
              <div class="settings-row">
                <span class="settings-label">Active Champion Model</span>
                <span class="settings-value">Random Forest v2.3</span>
              </div>
              <div class="settings-row">
                <span class="settings-label">Churn Risk Threshold</span>
                <span class="settings-value">0.50</span>
              </div>
              <div class="settings-row">
                <span class="settings-label">Retrain Schedule</span>
                <span class="settings-value">Weekly · Sundays 02:00</span>
              </div>
              <div class="settings-row">
                <span class="settings-label">Feature Count</span>
                <span class="settings-value">47 features</span>
              </div>
              <div class="settings-row">
                <span class="settings-label">Training Data Size</span>
                <span class="settings-value">7,043 records</span>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="settings-section">
              <div class="sec-title" style="margin-bottom:1rem;">🔔 Notifications</div>
              <div class="settings-row">
                <span class="settings-label">High-Risk Alerts</span>
                <span class="settings-value" style="color:#34D399;">Enabled</span>
              </div>
              <div class="settings-row">
                <span class="settings-label">Weekly Digest Email</span>
                <span class="settings-value" style="color:#34D399;">Enabled</span>
              </div>
              <div class="settings-row">
                <span class="settings-label">Slack Integration</span>
                <span class="settings-value" style="color:#FBBF24;">Pending setup</span>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            """
            <div class="settings-section">
              <div class="sec-title" style="margin-bottom:1rem;">👤 Account</div>
              <div class="settings-row">
                <span class="settings-label">Username</span>
                <span class="settings-value">alex.morgan</span>
              </div>
              <div class="settings-row">
                <span class="settings-label">Role</span>
                <span class="settings-value">Admin</span>
              </div>
              <div class="settings-row">
                <span class="settings-label">Email</span>
                <span class="settings-value">admin@churnsense.ai</span>
              </div>
              <div class="settings-row">
                <span class="settings-label">Last Login</span>
                <span class="settings-value">Today, 22:00</span>
              </div>
              <div class="settings-row">
                <span class="settings-label">2FA</span>
                <span class="settings-value" style="color:#34D399;">Active</span>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="settings-section">
              <div class="sec-title" style="margin-bottom:1rem;">🗄️ Database</div>
              <div class="settings-row">
                <span class="settings-label">Engine</span>
                <span class="settings-value">SQLite 3.x</span>
              </div>
              <div class="settings-row">
                <span class="settings-label">DB File</span>
                <span class="settings-value">churnsense.db</span>
              </div>
              <div class="settings-row">
                <span class="settings-label">Backup Schedule</span>
                <span class="settings-value">Daily · 03:00 UTC</span>
              </div>
              <div class="settings-row">
                <span class="settings-label">Status</span>
                <span class="settings-value" style="color:#34D399;">● Connected</span>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Risk threshold slider (live setting)
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="sec-title" style="margin-bottom:0.75rem;">⚙️ Risk Threshold Tuning</div>
        <div class="sec-sub" style="margin-bottom:1rem;">
          Adjust the probability cutoff that classifies a customer as High Risk.
          Lower values cast a wider net; higher values focus on near-certain churners.
        </div>
        """,
        unsafe_allow_html=True,
    )
    threshold = st.slider(
        "Churn Risk Threshold", min_value=0.10, max_value=0.90, value=0.50, step=0.05
    )
    if threshold < 0.35:
        st.warning(f"⚠️ Threshold {threshold:.0%} is aggressive — expect more false positives.")
    elif threshold > 0.70:
        st.info(f"ℹ️ Threshold {threshold:.0%} is conservative — high-confidence churners only.")
    else:
        st.success(f"✅ Threshold {threshold:.0%} — balanced precision / recall trade-off.")

    if st.button("💾 Save Configuration"):
        try:
            conn = sqlite3.connect(DB_PATH)
            conn.execute(
                "INSERT OR REPLACE INTO settings (config_key, config_value) VALUES ('risk_threshold', ?)",
                (str(threshold),),
            )
            conn.commit()
            conn.close()
            st.success(f"Configuration saved. New threshold: {threshold:.0%}")
        except Exception as e:
            st.error(f"Could not save to database: {e}")

    render_footer()


# ─── MAIN ─────────────────────────────────────────────────────────────────────

def main():
    inject_css()

    df_cust = load_customers()
    df_pred = load_predictions()

    selected = render_sidebar()

    if selected == "Dashboard":
        page_dashboard(df_cust, df_pred)
    elif selected == "Analytics":
        page_analytics(df_cust, df_pred)
    elif selected == "Projects":
        page_projects()
    elif selected == "Customers":
        page_customers(df_cust)
    elif selected == "Settings":
        page_settings()


if __name__ == "__main__":
    main()
