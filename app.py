import streamlit as st
import numpy as np
import pandas as pd
import io

# 1. KONFIGURASI HALAMAN
st.set_page_config(page_title="AHP DSS - Dashboard", page_icon="📐", layout="wide", initial_sidebar_state="expanded")

# 2. CUSTOM CSS GAYA SAAS CORPORATE (SEPERTI REFERENSI)
st.markdown("""
<style>
    /* Latar Belakang Utama Abu-abu Terang */
    .stApp {
        background-color: #f4f6f9;
        color: #1e293b;
    }
    /* Sidebar Putih Bersih */
    [data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #e2e8f0;
    }
    /* Logo Brand di Sidebar */
    .brand-logo {
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 1.4rem;
        font-weight: 800;
        color: #0f294a;
        padding-bottom: 1rem;
        border-bottom: 1px solid #f1f5f9;
        margin-bottom: 1rem;
    }
    /* Top Header Bar */
    .top-navbar {
        background-color: #ffffff;
        padding: 1rem 1.5rem;
        border-radius: 10px;
        border: 1px solid #e2e8f0;
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 1.2rem;
    }
    .top-navbar h2 {
        margin: 0;
        font-size: 1.35rem;
        color: #0f172a;
        font-weight: 700;
    }
    /* 4 Kartu KPI Atas */
    .kpi-card {
        background-color: #ffffff;
        padding: 1.1rem 1.3rem;
        border-radius: 10px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.03);
        height: 100%;
    }
    .kpi-label {
        font-size: 0.82rem;
        color: #64748b;
        font-weight: 500;
        margin-bottom: 0.3rem;
    }
    .kpi-value {
        font-size: 1.45rem;
        font-weight: 700;
        color: #0f172a;
    }
    /* Kartu Panel Putih */
    .panel-card {
        background-color: #ffffff;
        padding: 1.3rem;
        border-radius: 10px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.03);
    }
    .panel-title {
        font-size: 1.05rem;
        font-weight: 700;
        color: #0f172a;
        margin-bottom: 1rem;
    }
    /* Badge Hijau Konsisten */
    .badge-consistent {
        background-color: #dcfce7;
        color: #166534;
        padding: 6px 12px;
        border-radius: 20px;
        font-size: 0.82rem;
        font-weight: 600;
        display: inline-block;
        margin-bottom: 1rem;
    }
    .badge-inconsistent {
        background-color: #fee2e2;
        color: #991b1b;
        padding: 6px 12px;
        border-radius: 20px;
        font-size: 0.82rem;
        font-weight: 600;
        display: inline-block;
        margin-bottom: 1rem;
    }
    /* Progress Bar Kustom Hasil Perankingan */
    .rank-row {
        margin-bottom: 0.9rem;
    }
    .rank-header {
        display: flex;
        justify-content: space-between;
        font-size: 0.88rem;
        font-weight: 600;
        color: #334155;
        margin-bottom: 4px;
    }
    .bar-bg {
        background-color: #e2e8f0;
        border-radius: 6px;
        height: 16px;
        width: 100%;
        overflow: hidden;
    }
    .bar-fill {
        background-color: #1e3a5f;
        height: 100%;
        border-radius: 6px;
    }
    .footer-status {
        background-color: #dcfce7;
        color: #166534;
        text-align: center;
        padding: 8px;
        border-radius: 8px;
        font-weight: 600;
        font-size: 0.85rem;
        margin-top: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# INISIALISASI DATA SESSION STATE (AGAR DATA TERSIMPAN ANTAR MENU)
if "kriteria" not in st.session_state:
    st.session_state.kriteria = ["Harga", "Kualitas", "Fitur", "Garansi", "Desain"]
if "alternatif" not in st.session_state:
    st.session_state.alternatif = ["Alternatif A", "Alternatif B", "Alternatif C", "Alternatif D"]
if "mat_krit" not in st.session_state:
    n_k = len(st.session_state.kriteria)
    st.session_state.mat_krit = np.ones((n_k, n_k))
if "mat_alt" not in st.session_state:
    st.session_state.mat_alt = {}

RI_DICT = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49}
SKALA_OPTIONS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 0.5, 0.333, 0.25, 0.2, 0.167, 0.143, 0.125, 0.111]
SKALA_LABELS = {
    1: "1", 2: "2", 3: "3", 4: "4", 5: "5", 6: "6", 7: "7", 8: "8", 9: "9",
    0.5: "1/2", 0.333: "1/3", 0.25: "1/4", 0.2: "1/5", 0.167: "1/6", 0.143: "1/7", 0.125: "1/8", 0.111: "1/9"
}

def hitung_ahp(mat):
    n = mat.shape
    norm = mat / np.sum(mat, axis=0)
    w = np.mean(norm, axis=1)
    lmax = np.mean(np.dot(mat, w) / w)
    ci = (lmax - n) / (n - 1) if n > 1 else 0.0
    ri = RI_DICT.get(n, 1.49)
    cr = ci / ri if ri > 0 else 0.0
    return norm, w, lmax, ci, cr

# PASTIKAN UKURAN MATRIKS SELALU SINKRON DENGAN JUMLAH KRITERIA/ALTERNATIF
nk = len(st.session_state.kriteria)
na = len(st.session_state.alternatif)
if st.session_state.mat_krit.shape != (nk, nk):
    st.session_state.mat_krit = np.ones((nk, nk))
for k in st.session_state.kriteria:
    if k not in st.session_state.mat_alt or st.session_state.mat_alt[k].shape != (na, na):
        st.session_state.mat_alt[k] = np.ones((na, na))

# --- SIDEBAR MENU NAVIGASI (PERSIS GAMBAR) ---
with st.sidebar:
    st.markdown("""
    <div class="brand-logo">
        <span style="background:#1e3a5f; color:white; padding:4px 10px; border-radius:8px;">A</span>
        <span>AHP DSS</span>
    </div>
    """, unsafe_allow_html=True)
    
    menu = st.radio(
        "Navigasi Utama",
        options=[
            "🏠 Dashboard",
            "🗂️ Data Kriteria",
            "📋 Data Alternatif",
            "⚖️ Perbandingan Berpasangan",
            "✅ Hasil Perhitungan & CR",
            "🏆 Perankingan"
        ],
        label_visibility="collapsed"
    )

# HITUNG NILAI REAL-TIME UNTUK DASHBOARD & SEMUA HALAMAN
norm_k, bobot_k, lmax_k, ci_k, cr_k = hitung_ahp(st.session_state.mat_krit)
bobot_alt_semua = []
for k in st.session_state.kriteria:
    _, w_a, _, _, _ = hitung_ahp(st.session_state.mat_alt[k])
    bobot_alt_semua.append(w_a)

mat_skor = np.array(bobot_alt_semua).T
skor_akhir = np.dot(mat_skor, bobot_k)
df_rank = pd.DataFrame({"Alternatif": st.session_state.alternatif, "Skor": skor_akhir}).sort_values("Skor", ascending=False).reset_index(drop=True)
terbaik = df_rank.loc[0, "Alternatif"]

# --- TOP HEADER BAR ---
judul_halaman = menu.split(" ", 1)[1]
st.markdown(f"""
<div class="top-navbar">
    <h2>{judul_halaman}</h2>
    <div style="color:#64748b; font-size:0.9rem; font-weight:600;">👤 Admin Analytics</div>
</div>
""", unsafe_allow_html=True)

# --- 4 KARTU KPI ATAS (TAMPIL DI DASHBOARD) ---
if menu == "🏠 Dashboard":
    c1, c2, c3, c4 = st.columns(4)
    status_cr_teks = "Konsisten" if cr_k <= 0.1 else "Tidak Konsisten"
    c1.markdown(f"<div class='kpi-card'><div class='kpi-label'>Jumlah Kriteria</div><div class='kpi-value'>{nk}</div></div>", unsafe_allow_html=True)
    c2.markdown(f"<div class='kpi-card'><div class='kpi-label'>Jumlah Alternatif</div><div class='kpi-value'>{na}</div></div>", unsafe_allow_html=True)
    c3.markdown(f"<div class='kpi-card'><div class='kpi-label'>Consistency Ratio (CR)</div><div class='kpi-value'>{cr_k:.3f} <span style='font-size:0.95rem; font-weight:500; color:#64748b;'>({status_cr_teks})</span></div></div>", unsafe_allow_html=True)
    c4.markdown(f"<div class='kpi-card'><div class='kpi-label'>Alternatif Terbaik</div><div class='kpi-value'>📈 {terbaik}</div></div>", unsafe_allow_html=True)
    
    st.write("")
    
    # DUA KOLOM UTAMA: KIRI (MATRIKS GRID) & KANAN (HASIL PERANKINGAN)
    col_left, col_right = st.columns([1.65, 1], gap="medium")
    
    with col_left:
        with st.container(border=True):
            st.markdown("<div class='panel-title'>Matriks Perbandingan Berpasangan (Kriteria)</div>", unsafe_allow_html=True)
            
            # Header Kolom Matriks
            cols_header = st.columns([1.2] + [1]*nk)
            cols_header[0].markdown("**Criteria**")
            for idx, k_name in enumerate(st.session_state.kriteria):
                cols_header[idx+1].markdown(f"**{k_name}**")
                
            # Baris Matriks Interaktif Dropdown
            for i in range(nk):
                row_cols = st.columns([1.2] + [1]*nk)
                row_cols[0].markdown(f"<div style='padding-top:8px; font-weight:600; font-size:0.88rem;'>{st.session_state.kriteria[i]}</div>", unsafe_allow_html=True)
                for j in range(nk):
                    if i == j:
                        row_cols[j+1].selectbox(f"d_{i}_{j}", ["1"], disabled=True, key=f"dash_mat_{i}_{j}", label_visibility="collapsed")
                    elif i < j:
                        val_skrg = st.session_state.mat_krit[i, j]
                        idx_def = min(range(len(SKALA_OPTIONS)), key=lambda x: abs(SKALA_OPTIONS[x] - val_skrg))
                        pil = row_cols[j+1].selectbox(
                            f"m_{i}_{j}",
                            options=SKALA_OPTIONS,
                            format_func=lambda x: SKALA_LABELS[x],
                            index=idx_def,
                            key=f"dash_mat_{i}_{j}",
                            label_visibility="collapsed"
                        )
                        st.session_state.mat_krit[i, j] = pil
                        st.session_state.mat_krit[j, i] = 1.0 / pil
                    else:
                        inv_val = st.session_state.mat_krit[i, j]
                        lbl_inv = f"{inv_val:.2f}" if inv_val < 1 else f"{int(round(inv_val))}"
                        row_cols[j+1].selectbox(f"inv_{i}_{j}", [lbl_inv], disabled=True, key=f"dash_inv_{i}_{j}", label_visibility="collapsed")

    with col_right:
        with st.container(border=True):
            st.markdown("<div class='panel-title'>Hasil Perankingan</div>", unsafe_allow_html=True)
            if cr_k <= 0.1:
