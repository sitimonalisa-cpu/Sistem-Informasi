import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px
import io

# 1. KONFIGURASI HALAMAN
st.set_page_config(
    page_title="SPK Metode AHP - Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. CUSTOM CSS UNTUK TAMPILAN MODERN
st.markdown("""
<style>
    .hero-banner {
        background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
        padding: 2rem;
        border-radius: 15px;
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.2);
    }
    .hero-banner h1 {
        color: white;
        margin: 0;
        font-size: 2rem;
        font-weight: 700;
    }
    .hero-banner p {
        color: #e0e7ff;
        margin-top: 0.5rem;
        font-size: 1.05rem;
    }
    .winner-card {
        background: linear-gradient(135deg, #059669 0%, #10b981 100%);
        padding: 1.5rem;
        border-radius: 12px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 12px rgba(16, 185, 129, 0.25);
        margin-bottom: 1rem;
    }
    .winner-card h2 {
        color: white;
        margin: 0.3rem 0;
        font-size: 1.8rem;
    }
    .sidebar-card {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 12px;
        margin-bottom: 12px;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #f1f5f9;
        border-radius: 8px 8px 0px 0px;
        padding: 10px 20px;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background-color: #3b82f6 !important;
        color: white !important;
    }
</style>
""", unsafe_allow_html=True)

# 3. HEADER UTAMA
st.markdown("""
<div class="hero-banner">
    <h1>📊 Sistem Pendukung Keputusan (SPK) — Metode AHP</h1>
    <p>Analisis Perbandingan Berpasangan, Validasi Rasio Konsistensi, dan Pemeringkatan Alternatif Terbaik secara Real-Time.</p>
</div>
""", unsafe_allow_html=True)

# DATA PRESET STUDI KASUS
PRESET_CASES = {
    "🏢 Pemilihan Vendor / Supplier": {
        "kriteria": ["Harga", "Kualitas", "Pelayanan", "Lokasi"],
        "alternatif": ["Vendor A", "Vendor B", "Vendor C"]
    },
    "🎓 Penerima Beasiswa": {
        "kriteria": ["IPK", "Penghasilan Ortu", "Tanggungan", "Prestasi"],
        "alternatif": ["Mahasiswa 1", "Mahasiswa 2", "Mahasiswa 3"]
    },
    "👔 Karyawan Terbaik": {
        "kriteria": ["Kedisiplinan", "Kualitas Kerja", "Target", "Kerja Sama"],
        "alternatif": ["Andi", "Budi", "Citra", "Dewi"]
    },
    "✏️ Input Manual Kustom": {
        "kriteria": ["Kriteria 1", "Kriteria 2", "Kriteria 3"],
        "alternatif": ["Alternatif A", "Alternatif B", "Alternatif C"]
    }
}

# TABEL RANDOM INDEX (RI) SAATY
RI_DICT = {
    1: 0.00, 2: 0.00, 3: 0.58, 4: 0.90, 5: 1.12,
    6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49,
    11: 1.51, 12: 1.48, 13: 1.56, 14: 1.57, 15: 1.59
}

# SKALA SAATY
SAATY_OPTIONS = {
    "1 — Sama penting": 1.0,
    "2 — Mendekati sedikit lebih penting": 2.0,
    "3 — Sedikit lebih penting": 3.0,
    "4 — Mendekati lebih penting": 4.0,
    "5 — Lebih penting": 5.0,
    "6 — Mendekati sangat penting": 6.0,
    "7 — Sangat penting": 7.0,
    "8 — Mendekati mutlak penting": 8.0,
    "9 — Mutlak lebih penting": 9.0,
    "1/2 — Kebalikan (0.50)": 1/2,
    "1/3 — Kebalikan (0.33)": 1/3,
    "1/4 — Kebalikan (0.25)": 1/4,
    "1/5 — Kebalikan (0.20)": 1/5,
    "1/6 — Kebalikan (0.17)": 1/6,
    "1/7 — Kebalikan (0.14)": 1/7,
    "1/8 — Kebalikan (0.12)": 1/8,
    "1/9 — Kebalikan (0.11)": 1/9,
}

# FUNGSI PERHITUNGAN AHP
def hitung_ahp(matrix):
    n = matrix.shape
    col_sums = np.sum(matrix, axis=0)
    norm_matrix = matrix / col_sums
    weights = np.mean(norm_matrix, axis=1)
    
    weighted_sum = np.dot(matrix, weights)
    lambda_max = np.mean(weighted_sum / weights)
    ci = (lambda_max - n) / (n - 1) if n > 1 else 0.0
    ri = RI_DICT.get(n, 1.49)
    cr = ci / ri if ri > 0 else 0.0
    
    return norm_matrix, weights, lambda_max, ci, cr

# FUNGSI FORM MATRIKS BERBINGKAI RAPI
def buat_form_matriks(items, prefix_key):
    n = len(items)
    matrix = np.ones((n, n))
    
    st.info("💡 **Petunjuk:** Pilih tingkat kepentingan elemen di **sebelah kiri** dibandingkan elemen di **sebelah kanan**.")
    for i in range(n):
        for j in range(i + 1, n):
            with st.container(border=True):
                col1, col2, col3 = st.columns([1.2, 2, 1.2])
                with col1:
                    st.markdown(f"<div style='text-align:right; padding-top:6px; font-weight:600; color:#1e3a8a;'>{items[i]}</div>", unsafe_allow_html=True)
                with col2:
                    pilihan = st.selectbox(
                        label=f"{items[i]} vs {items[j]}",
                        options=list(SAATY_OPTIONS.keys()),
                        index=0,
                        key=f"{prefix_key}_{i}_{j}",
                        label_visibility="collapsed"
                    )
                    nilai = SAATY_OPTIONS[pilihan]
                    matrix[i, j] = nilai
                    matrix[j, i] = 1.0 / nilai
                with col3:
                    st.markdown(f"<div style='text-align:left; padding-top:6px; font-weight:600; color:#475569;'>{items[j]}</div>", unsafe_allow_html=True)
    return matrix

# --- SIDEBAR PANEL INTERAKTIF & MODERN ---
with st.sidebar:
    st.markdown("### ⚙️ Pengaturan Studi Kasus")
    
    pilihan_preset = st.selectbox(
        "🎯 Pilih Template Cepat:",
        options=list(PRESET_CASES.keys()),
        index=0
    )
    
    data_terpilih = PRESET_CASES[pilihan_preset]
    
    st.divider()
    
    # Input Kriteria Menggunakan Tabel Interaktif
    st.markdown("#### 📌 Daftar Kriteria")
    st.caption("Klik sel untuk mengubah nama, atau klik **+** di bawah tabel untuk menambah.")
    df_krit_init = pd.DataFrame({"Nama Kriteria": data_terpilih["kriteria"]})
    edited_krit = st.data_editor(
        df_krit_init,
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
        key=f"editor_krit_{pilihan_preset}"
    )
    
    # Input Alternatif Menggunakan Tabel Interaktif
    st.markdown("#### 🏢 Daftar Alternatif")
    st.caption("Klik sel untuk mengubah kandidat, atau klik **+** untuk menambah.")
    df_alt_init = pd.DataFrame({"Nama Alternatif": data_terpilih["alternatif"]})
    edited_alt = st.data_editor(
        df_alt_init,
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
        key=f"editor_alt_{pilihan_preset}"
    )
    
    # Bersihkan data kosong
    kriteria = [str(k).strip() for k in edited_krit["Nama Kriteria"].dropna() if str(k).strip() != ""]
    alternatif = [str(a).strip() for a in edited_alt["Nama Alternatif"].dropna() if str(a).strip() != ""]
    
    st.divider()
    c_side1, c_side2 = st.columns(2)
    c_side1.metric("Total Kriteria", f"{len(kriteria)}")
    c_side2.metric("Total Alternatif", f"{len(alternatif)}")

if len(kriteria) < 2 or len(alternatif) < 2:
    st.warning("⚠️ Harap masukkan minimal **2 Kriteria** dan **2 Alternatif** pada tabel di panel sebelah kiri.")
    st.stop()

# --- NAVIGASI TAB ---
tab1, tab2, tab3 = st.tabs([
    "⚖️ Tahap 1: Bobot Kriteria",
    "🏢 Tahap 2: Nilai Alternatif",
    "🏆 Tahap 3: Hasil & Peringkat"
])

# ================= TAB 1: KRITERIA =================
with tab1:
    col_kiri, col_kanan = st.columns([1.2, 1], gap="large")
    
    with col_kiri:
        st.subheader("Input Perbandingan Kriteria")
        matriks_kriteria = buat_form_matriks(kriteria, "krit")
        norm_k, bobot_k, lmax_k, ci_k, cr_k = hitung_ahp(matriks_kriteria)
        
    with col_kanan:
        st.subheader("Hasil Bobot & Konsistensi")
        
        m1, m2, m3 = st.columns(3)
        m1.metric("λ Maks", f"{lmax_k:.4f}")
        m2.metric("Index (CI)", f"{ci_k:.4f}")
        m3.metric("Rasio (CR)", f"{cr_k:.4f}", delta="Sah" if cr_k <= 0.1 else "Revisi!", delta_color="normal" if cr_k <= 0.1 else "inverse")
        
        if cr_k <= 0.1:
            st.success("✅ **KONSISTEN (CR ≤ 0.1)** — Perbandingan kriteria valid.")
        else:
            st.error("❌ **TIDAK KONSISTEN (CR > 0.1)** — Harap sesuaikan skala perbandingan.")
            
        df_bobot_k = pd.DataFrame({
            "Kriteria": kriteria,
            "Bobot Prioritas": bobot_k,
            "Persentase (%)": bobot_k * 100
        }).sort_values(by="Bobot Prioritas", ascending=False)
        
        st.dataframe(
            df_bobot_k,
            column_config={
                "Bobot Prioritas": st.column_config.NumberColumn(format="%.4f"),
                "Persentase (%)": st.column_config.ProgressColumn(format="%.1f%%", min_value=0, max_value=100)
            },
            hide_index=True,
            use_container_width=True
        )
        
        fig_donut = px.pie(
            df_bobot_k, 
            values="Bobot Prioritas", 
            names="Kriteria", 
            hole=0.45,
            title="Proporsi Bobot Antar Kriteria",
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        fig_donut.update_layout(margin=dict(t=40, b=10, l=10, r=10), height=280)
        st.plotly_chart(fig_donut, use_container_width=True)

    with st.expander("🔍 Lihat Detail Matriks Perbandingan Berpasangan Kriteria"):
        df_mat_k = pd.DataFrame(matriks_kriteria, index=kriteria, columns=kriteria)
        st.dataframe(df_mat_k.style.format("{:.3f}"), use_container_width=True)

# ================= TAB 2: ALTERNATIF =================
bobot_alternatif_semua = []
status_konsistensi_alt = []

with tab2:
    st.subheader("Perbandingan Antar Alternatif pada Setiap Kriteria")
    
    for idx, k in enumerate(kriteria):
        with st.expander(f"📌 Kriteria {idx+1}: {k} (Bobot Kriteria: {bobot_k[idx]*100:.1f}%)", expanded=(idx == 0)):
