 import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px
import io

st.set_page_config(page_title="SPK Metode AHP", page_icon="📊", layout="wide")

st.markdown("""
<style>
.hero-banner {
    background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
    padding: 1.8rem;
    border-radius: 14px;
    color: white;
    margin-bottom: 1.5rem;
}
.hero-banner h1 { color: white; margin: 0; font-size: 1.9rem; }
.hero-banner p { color: #e0e7ff; margin-top: 0.4rem; }
.winner-card {
    background: linear-gradient(135deg, #059669 0%, #10b981 100%);
    padding: 1.4rem;
    border-radius: 12px;
    color: white;
    text-align: center;
    margin-bottom: 1rem;
}
.winner-card h2 { color: white; margin: 0.2rem 0; }
</style>
<div class="hero-banner">
    <h1>📊 Sistem Pendukung Keputusan (SPK) — Metode AHP</h1>
    <p>Analisis Perbandingan Berpasangan, Validasi Rasio Konsistensi, dan Pemeringkatan Alternatif Terbaik.</p>
</div>
""", unsafe_allow_html=True)

PRESET = {
    "🏢 Pemilihan Vendor": (["Harga", "Kualitas", "Pelayanan", "Lokasi"], ["Vendor A", "Vendor B", "Vendor C"]),
    "🎓 Penerima Beasiswa": (["IPK", "Penghasilan Ortu", "Tanggungan", "Prestasi"], ["Mahasiswa 1", "Mahasiswa 2", "Mahasiswa 3"]),
    "👔 Karyawan Terbaik": (["Kedisiplinan", "Kualitas Kerja", "Target", "Kerja Sama"], ["Andi", "Budi", "Citra"]),
    "✏️ Input Manual": (["Kriteria 1", "Kriteria 2", "Kriteria 3"], ["Alternatif A", "Alternatif B", "Alternatif C"])
}

RI_DICT = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49}

SAATY = {
    "1 — Sama penting": 1.0, "2 — Mendekati sedikit lebih penting": 2.0, "3 — Sedikit lebih penting": 3.0,
    "4 — Mendekati lebih penting": 4.0, "5 — Lebih penting": 5.0, "6 — Mendekati sangat penting": 6.0,
    "7 — Sangat penting": 7.0, "8 — Mendekati mutlak penting": 8.0, "9 — Mutlak lebih penting": 9.0,
    "1/2 — Kebalikan (0.50)": 0.5, "1/3 — Kebalikan (0.33)": 1/3, "1/4 — Kebalikan (0.25)": 0.25,
    "1/5 — Kebalikan (0.20)": 0.2, "1/6 — Kebalikan (0.17)": 1/6, "1/7 — Kebalikan (0.14)": 1/7,
    "1/8 — Kebalikan (0.12)": 1/8, "1/9 — Kebalikan (0.11)": 1/9
}

def hitung_ahp(mat):
    n = mat.shape[0]
    norm = mat / np.sum(mat, axis=0)
    w = np.mean(norm, axis=1)
    lmax = np.mean(np.dot(mat, w) / w)
    ci = (lmax - n) / (n - 1) if n > 1 else 0.0
    ri = RI_DICT.get(n, 1.49)
    cr = ci / ri if ri > 0 else 0.0
    return norm, w, lmax, ci, cr

def form_matriks(items, key_prefix):
    n = len(items)
    mat = np.ones((n, n))
    st.info("💡 Pilih tingkat kepentingan elemen **kiri** dibandingkan elemen **kanan**:")
    for i in range(n):
        for j in range(i + 1, n):
            with st.container(border=True):
                c1, c2, c3 = st.columns([1.2, 2, 1.2])
                c1.markdown(f"<div style='text-align:right;padding-top:6px;font-weight:600;color:#1e3a8a;'>{items[i]}</div>", unsafe_allow_html=True)
                pil = c2.selectbox(f"{items[i]} vs {items[j]}", list(SAATY.keys()), key=f"{key_prefix}_{i}_{j}", label_visibility="collapsed")
                val = SAATY[pil]
                mat[i, j] = val
                mat[j, i] = 1.0 / val
                c3.markdown(f"<div style='text-align:left;padding-top:6px;font-weight:600;color:#475569;'>{items[j]}</div>", unsafe_allow_html=True)
    return mat

with st.sidebar:
    st.markdown("### ⚙️ Pengaturan Data")
    pilih_case = st.selectbox("🎯 Template Studi Kasus:", list(PRESET.keys()))
    def_k, def_a = PRESET[pilih_case]
    st.divider()
    st.markdown("#### 📌 Daftar Kriteria")
    ed_k = st.data_editor(pd.DataFrame({"Kriteria": def_k}), num_rows="dynamic", use_container_width=True, hide_index=True, key=f"k_{pilih_case}")
    st.markdown("#### 🏢 Daftar Alternatif")
    ed_a = st.data_editor(pd.DataFrame({"Alternatif": def_a}), num_rows="dynamic", use_container_width=True, hide_index=True, key=f"a_{pilih_case}")
    kriteria = [str(x).strip() for x in ed_k["Kriteria"].dropna() if str(x).strip()]
    alternatif = [str(x).strip() for x in ed_a["Alternatif"].dropna() if str(x).strip()]
    st.divider()
    m_k, m_a = st.columns(2)
    m_k.metric("Kriteria", len(kriteria))
    m_a.metric("Alternatif", len(alternatif))

if len(kriteria) < 2 or len(alternatif) < 2:
    st.warning("⚠️ Masukkan minimal **2 Kriteria** dan **2 Alternatif** di tabel sebelah kiri.")
    st.stop()

t1, t2, t3 = st.tabs(["⚖️ 1. Bobot Kriteria", "🏢 2. Nilai Alternatif", "🏆 3. Hasil & Peringkat"])

with t1:
    ck1, ck2 = st.columns([1.2, 1], gap="large")
    with ck1:
        st.subheader("Perbandingan Kriteria")
        mat_k = form_matriks(kriteria, "krit")
        _, bobot_k, lmax_k, ci_k, cr_k = hitung_ahp(mat_k)
    with ck2:
        st.subheader("Bobot & Uji Konsistensi")
        s1, s2, s3 = st.columns(3)
        s1.metric("λ Maks", f"{lmax_k:.4f}")
        s2.metric("CI", f"{ci_k:.4f}")
        s3.metric("CR", f"{cr_k:.4f}", delta="Sah" if cr_k <= 0.1 else "Revisi!", delta_color="normal" if cr_k <= 0.1 else "inverse")
        if cr_k <= 0.1:
            st.success("✅ **KONSISTEN (CR ≤ 0.1)**")
        else:
            st.error("❌ **TIDAK KONSISTEN (CR > 0.1)**")
        df_bk = pd.DataFrame({"Kriteria": kriteria, "Bobot": bobot_k, "Persen": bobot_k * 100}).sort_values("Bobot", ascending=False)
        st.dataframe(df_bk, column_config={"Bobot": st.column_config.NumberColumn(format="%.4f"), "Persen": st.column_config.ProgressColumn(format="%.1f%%", min_value=0, max_value=100)}, hide_index=True, use_container_width=True)
        fig1 = px.pie(df_bk, values="Bobot", names="Kriteria", hole=0.45, title="Proporsi Bobot Kriteria")
        fig1.update_layout(margin=dict(t=40, b=10, l=10, r=10), height=260)
        st.plotly_chart(fig1, use_container_width=True)

bobot_alt_list = []
cr_alt_list = []

with t2:
    st.subheader("Perbandingan Alternatif Tiap Kriteria")
    for idx, k in enumerate(kriteria):
        with st.expander(f"📌 Kriteria {idx+1}: {k} ({bobot_k[idx]*100:.1f}%)", expanded=(idx == 0)):
            ca1, ca2 = st.columns([1.3, 1], gap="medium")
            with ca1:
                mat_a = form_matriks(alternatif, f"alt_{idx}")
                _, bobot_a, _, _, cr_a = hitung_ahp(mat_a)
                bobot_alt_list.append(bobot_a)
                cr_alt_list.append((k, cr_a))
            with ca2:
                st.markdown("**Skor Lokal Alternatif**")
                st.success(f"✅ Konsisten (CR = {cr_a:.4f})") if cr_a <= 0.1 else st.error(f"❌ Tidak Konsisten (CR = {cr_a:.4f})")
                df_a = pd.DataFrame({"Alternatif": alternatif, "Bobot": bobot_a, "Persen": bobot_a * 100}).sort_values("Bobot", ascending=False)
                st.dataframe(df_a, column_config={"Bobot": st.column_config.NumberColumn(format="%.4f"), "Persen": st.column_config.ProgressColumn(format="%.1f%%", min_value=0, max_value=100)}, hide_index=True, use_container_width=True)

with t3:
    if cr_k > 0.1 or any(c > 0.1 for _, c in cr_alt_list):
        st.warning("⚠️ Masih terdapat matriks dengan **CR > 0.1**. Harap perbaiki konsistensi penilaian.")
    mat_skor = np.array(bobot_alt_list).T
    skor_total = np.dot(mat_skor, bobot_k)
    df_res = pd.DataFrame(mat_skor, columns=kriteria)
    df_res.insert(0, "Alternatif", alternatif)
    df_res["Skor Total"] = skor_total
    df_res["Persen"] = skor_total * 100
    df_res = df_res.sort_values("Skor Total", ascending=False).reset_index(drop=True)
    df_res.insert(0, "Peringkat", [f"🥇 #{i}" if i==1 else f"🥈 #{i}" if i==2 else f"🥉 #{i}" if i==3 else f"#{i}" for i in range(1, len(df_res)+1)])
    
    st.markdown(f"<div class='winner-card'><div>🏆 REKOMENDASI TERBAIK</div><h2>{df_res.loc[0, 'Alternatif']}</h2><div>Skor Akhir: <b>{df_res.loc[0, 'Skor Total']:.4f}</b> ({df_res.loc[0, 'Persen']:.2f}%)</div></div>", unsafe_allow_html=True)
    
    cr1, cr2 = st.columns([1.2, 1], gap="large")
    with cr1:
        st.subheader("Tabel Perankingan")
        f_cfg = {c: st.column_config.NumberColumn(format="%.4f") for c in kriteria + ["Skor Total"]}
        f_cfg["Persen"] = st.column_config.ProgressColumn(format="%.1f%%", min_value=0, max_value=100)
        st.dataframe(df_res, column_config=f_cfg, hide_index=True, use_container_width=True)
    with cr2:
        st.subheader("Grafik Skor Akhir")
        fig2 = px.bar(df_res, x="Alternatif", y="Skor Total", color="Alternatif", text=df_res["Skor Total"].apply(lambda x: f"{x:.4f}"))
        fig2.update_traces(textposition="outside")
        fig2.update_layout(showlegend=False, yaxis_range=[0, max(skor_total)*1.2], height=330)
        st.plotly_chart(fig2, use_container_width=True)
        
    st.divider()
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df_res.drop(columns=["Persen"]).to_excel(writer, sheet_name="Ranking", index=False)
        df_bk.to_excel(writer, sheet_name="Bobot_Kriteria", index=False)
    st.download_button("📥 Unduh Laporan Excel (.xlsx)", data=buf.getvalue(), file_name="Laporan_SPK_AHP.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", type="primary")
