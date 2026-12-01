import streamlit as st
import numpy as np
import pandas as pd
import io

# Konfigurasi Halaman
st.set_page_config(page_title="Sistem SPK Metode AHP", layout="wide")
st.title("📊 Sistem Pendukung Keputusan - Metode AHP")
st.markdown("Aplikasi perhitungan bobot prioritas, uji konsistensi, dan perankingan alternatif menggunakan *Analytical Hierarchy Process*.")

# Tabel Random Index (RI) standar Saaty untuk n = 1 s.d. 15
RI_DICT = {
    1: 0.00, 2: 0.00, 3: 0.58, 4: 0.90, 5: 1.12,
    6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49,
    11: 1.51, 12: 1.48, 13: 1.56, 14: 1.57, 15: 1.59
}

# Opsi Skala Perbandingan Saaty
SAATY_OPTIONS = {
    "1 - Sama penting": 1.0,
    "2 - Mendekati sedikit lebih penting": 2.0,
    "3 - Sedikit lebih penting": 3.0,
    "4 - Mendekati lebih penting": 4.0,
    "5 - Lebih penting": 5.0,
    "6 - Mendekati sangat penting": 6.0,
    "7 - Sangat penting": 7.0,
    "8 - Mendekati mutlak penting": 8.0,
    "9 - Mutlak lebih penting": 9.0,
    "1/2 - Kebalikan (0.50)": 1/2,
    "1/3 - Kebalikan (0.33)": 1/3,
    "1/4 - Kebalikan (0.25)": 1/4,
    "1/5 - Kebalikan (0.20)": 1/5,
    "1/6 - Kebalikan (0.17)": 1/6,
    "1/7 - Kebalikan (0.14)": 1/7,
    "1/8 - Kebalikan (0.12)": 1/8,
    "1/9 - Kebalikan (0.11)": 1/9,
}

# Fungsi Perhitungan Matriks AHP
def hitung_ahp(matrix):
    n = matrix.shape[0]
    col_sums = np.sum(matrix, axis=0)
    norm_matrix = matrix / col_sums
    weights = np.mean(norm_matrix, axis=1)
    
    # Uji Konsistensi
    weighted_sum = np.dot(matrix, weights)
    lambda_max = np.mean(weighted_sum / weights)
    ci = (lambda_max - n) / (n - 1) if n > 1 else 0.0
    ri = RI_DICT.get(n, 1.49)
    cr = ci / ri if ri > 0 else 0.0
    
    return norm_matrix, weights, lambda_max, ci, cr

# Fungsi Antarmuka Input Matriks Berpasangan
def buat_form_matriks(items, prefix_key):
    n = len(items)
    matrix = np.ones((n, n))
    
    st.caption("Pilih tingkat kepentingan elemen di sebelah **Kiri** dibandingkan elemen di sebelah **Kanan**:")
    for i in range(n):
        for j in range(i + 1, n):
            col1, col2, col3 = st.columns([2, 3, 2])
            with col1:
                st.markdown(f"**{items[i]}**")
            with col2:
                pilihan = st.selectbox(
                    label=f"Perbandingan {items[i]} vs {items[j]}",
                    options=list(SAATY_OPTIONS.keys()),
                    index=0,
                    key=f"{prefix_key}_{i}_{j}",
                    label_visibility="collapsed"
                )
                nilai = SAATY_OPTIONS[pilihan]
                matrix[i, j] = nilai
                matrix[j, i] = 1.0 / nilai
            with col3:
                st.markdown(f"**{items[j]}**")
    return matrix

# --- SIDEBAR: INPUT DATA MASTER ---
with st.sidebar:
    st.header("1. Data Kriteria & Alternatif")
    kriteria_input = st.text_area(
        "Daftar Kriteria (pisahkan dengan baris baru)",
        value="Harga\nKualitas\nPelayanan\nLokasi",
        height=120
    )
    alternatif_input = st.text_area(
        "Daftar Alternatif (pisahkan dengan baris baru)",
        value="Vendor A\nVendor B\nVendor C",
        height=120
    )

kriteria = [k.strip() for k in kriteria_input.split("\n") if k.strip()]
alternatif = [a.strip() for a in alternatif_input.split("\n") if a.strip()]

if len(kriteria) < 2 or len(alternatif) < 2:
    st.warning("⚠️ Masukkan minimal **2 Kriteria** dan **2 Alternatif** di panel sebelah kiri untuk memulai perhitungan.")
    st.stop()

# --- TAB NAVIGASI UTAMA ---
tab1, tab2, tab3 = st.tabs([
    "⚖️ 1. Perbandingan Kriteria",
    "🏢 2. Perbandingan Alternatif",
    "🏆 3. Hasil & Perankingan"
])

# TAB 1: PERBANDINGAN KRITERIA
with tab1:
    st.subheader("Perbandingan Berpasangan Antar Kriteria")
    matriks_kriteria = buat_form_matriks(kriteria, "krit")
    norm_k, bobot_k, lmax_k, ci_k, cr_k = hitung_ahp(matriks_kriteria)
    
    st.divider()
    col_mat, col_res = st.columns([3, 2])
    with col_mat:
        st.markdown("**Matriks Perbandingan Kriteria**")
        df_mat_k = pd.DataFrame(matriks_kriteria, index=kriteria, columns=kriteria)
        st.dataframe(df_mat_k.style.format("{:.3f}"), use_container_width=True)
    with col_res:
        st.markdown("**Bobot Prioritas & Uji Konsistensi**")
        df_bobot_k = pd.DataFrame({"Kriteria": kriteria, "Bobot": bobot_k})
        st.dataframe(df_bobot_k.style.format({"Bobot": "{:.4f}"}), use_container_width=True)
        
        st.write(f"- **λ Maks:** `{lmax_k:.4f}`")
        st.write(f"- **Consistency Index (CI):** `{ci_k:.4f}`")
        st.write(f"- **Consistency Ratio (CR):** `{cr_k:.4f}`")
        
        if cr_k <= 0.1:
            st.success("✅ **KONSISTEN** (CR ≤ 0.1). Penilaian kriteria sah.")
        else:
            st.error("❌ **TIDAK KONSISTEN** (CR > 0.1). Harap revisi perbandingan di atas!")

# TAB 2: PERBANDINGAN ALTERNATIF TIAP KRITERIA
bobot_alternatif_semua = []
status_konsistensi_alt = []

with tab2:
    st.subheader("Perbandingan Antar Alternatif Berdasarkan Setiap Kriteria")
    for idx, k in enumerate(kriteria):
        with st.expander(f"📌 Kriteria: {k} (Bobot: {bobot_k[idx]:.4f})", expanded=(idx == 0)):
            mat_alt = buat_form_matriks(alternatif, f"alt_{idx}")
            _, bobot_a, _, _, cr_a = hitung_ahp(mat_alt)
            bobot_alternatif_semua.append(bobot_a)
            status_konsistensi_alt.append((k, cr_a))
            
            df_a = pd.DataFrame({"Alternatif": alternatif, f"Bobot ({k})": bobot_a})
            st.dataframe(df_a.style.format({f"Bobot ({k})": "{:.4f}"}), use_container_width=True)
            
            if cr_a <= 0.1:
                st.success(f"✅ Konsisten (CR = {cr_a:.4f})")
            else:
                st.error(f"❌ Tidak Konsisten (CR = {cr_a:.4f}) - Periksa kembali nilai perbandingan.")

# TAB 3: HASIL AKHIR & PERANKINGAN
with tab3:
    st.subheader("Hasil Akhir Keputusan & Perankingan")
    
    tidak_konsisten = [nama for nama, cr_val in status_konsistensi_alt if cr_val > 0.1]
    if cr_k > 0.1 or tidak_konsisten:
        st.warning("⚠️ Terdapat matriks dengan **CR > 0.1**. Hasil ranking tetap ditampilkan, namun disarankan memperbaiki konsistensi penilaian terlebih dahulu.")
    
    # Susun Matriks Bobot Alternatif
    matriks_skor_alt = np.array(bobot_alternatif_semua).T
    skor_akhir = np.dot(matriks_skor_alt, bobot_k)
    
    # Buat Tabel Hasil Lengkap
    df_hasil = pd.DataFrame(matriks_skor_alt, columns=kriteria)
    df_hasil.insert(0, "Alternatif", alternatif)
    df_hasil["Skor Total"] = skor_akhir
    df_hasil = df_hasil.sort_values(by="Skor Total", ascending=False).reset_index(drop=True)
    df_hasil.insert(0, "Peringkat", range(1, len(df_hasil) + 1))
    
    st.dataframe(
        df_hasil.style.format({col: "{:.4f}" for col in kriteria + ["Skor Total"]}),
        use_container_width=True
    )
    
    # Grafik Visualisasi Ranking
    st.markdown("### Grafik Perbandingan Skor Akhir")
    chart_data = df_hasil.set_index("Alternatif")["Skor Total"]
    st.bar_chart(chart_data)
    
    pemenang = df_hasil.iloc[0]["Alternatif"]
    skor_tertinggi = df_hasil.iloc[0]["Skor Total"]
    st.success(f"🏆 Rekomendasi Terbaik adalah **{pemenang}** dengan skor akhir **{skor_tertinggi:.4f}**.")
    
    # --- FITUR UNDUH LAPORAN EXCEL ---
    st.divider()
    st.markdown("### 📥 Unduh Laporan Perhitungan")
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        df_hasil.to_excel(writer, sheet_name='Hasil Perankingan', index=False)
        df_bobot_k.to_excel(writer, sheet_name='Bobot Kriteria', index=False)
        df_mat_k.to_excel(writer, sheet_name='Matriks Kriteria')
    
    st.download_button(
        label="📊 Unduh Laporan Lengkap (.xlsx)",
        data=buffer.getvalue(),
        file_name="Laporan_Hasil_SPK_AHP.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
