# analisis.py
import pandas as pd
from pathlib import Path

# ==============================================================================
# TUJUAN DASHBOARD:
# Menganalisis perkembangan katalog tayangan Netflix (Movie vs TV Show),
# tren penambahan konten bulanan dan pertumbuhan tahunan, serta distribusi
# durasi/season berdasarkan kategori untuk ditampilkan pada dashboard.
# ==============================================================================

# ------------------------------------------------------------------------------
# LANGKAH 1: MEMBACA DATA BERSIH & PEMETAAN KOLOM
# ------------------------------------------------------------------------------
# Pemetaan Kolom Dataset Netflix:
# - Waktu     : date_added, release_year
# - Angka     : durasi_angka (ekstrak dari kolom duration), release_year
# - Kategori  : type, rating, country, listed_in
# - Identitas : show_id, title

df = pd.read_csv(
    Path("data") / "netflix_bersih_2.csv",
    sep=",",
    parse_dates=["date_added"]
)

# Membersihkan spasi jika ada yang belum ter-parse otomatis menjadi datetime
df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce")

# Ekstrak angka dari kolom 'duration' (contoh: "90 min" -> 90, "2 Seasons" -> 2)
df["durasi_angka"] = df["duration"].str.extract(r"(\d+)").astype(float)

print("=== LANGKAH 1: INFO DATA BERSIH ===")
print(df.shape)
print(df.dtypes)

# Menyiapkan folder khusus untuk menyimpan semua hasil analisis format .csv
folder_hasil = Path("hasil_analisis")
folder_hasil.mkdir(exist_ok=True)

# ------------------------------------------------------------------------------
# LANGKAH 2: KOLOM TURUNAN DARI TANGGAL
# ------------------------------------------------------------------------------
tgl = df["date_added"]

df["tahun"] = tgl.dt.year
df["bulan"] = tgl.dt.to_period("M").dt.to_timestamp()
df["nama_hari"] = tgl.dt.day_name()

# ------------------------------------------------------------------------------
# LANGKAH 3: KPI UTAMA
# ------------------------------------------------------------------------------
total_tayangan = df["show_id"].nunique()
total_movie = df[df["type"] == "Movie"]["show_id"].nunique()
rasio_movie = round((total_movie / total_tayangan) * 100, 2)
rata2_tahun_rilis = round(df["release_year"].mean(), 1)
jumlah_negara = df["country"].nunique()

kpi_utama = pd.DataFrame({
    "indikator_kpi": [
        "Total Tayangan Unik",
        "Persentase Rasio Movie (%)",
        "Rata-rata Tahun Rilis",
        "Jumlah Negara Produsen"
    ],
    "nilai": [
        total_tayangan,
        rasio_movie,
        rata2_tahun_rilis,
        jumlah_negara
    ]
})

print("\n=== LANGKAH 3: KPI UTAMA ===")
print(kpi_utama)
kpi_utama.to_csv(folder_hasil / "01_kpi_utama.csv", index=False)

# ------------------------------------------------------------------------------
# LANGKAH 4: RINGKAS PER KELOMPOK (GROUPBY, AGG, PIVOT_TABLE)
# ------------------------------------------------------------------------------
# A. Beberapa ringkasan sekaligus menggunakan .agg()
ringkas = (
    df.groupby("type")
    .agg(
        total=("durasi_angka", "sum"),
        banyak=("show_id", "count"),
        rata2=("durasi_angka", "mean"),
    )
    .sort_values("total", ascending=False)
    .reset_index()
)
ringkas["rata2"] = ringkas["rata2"].round(2)

print("\n=== LANGKAH 4A: RINGKASAN PER KELOMPOK (TYPE) ===")
print(ringkas)
ringkas.to_csv(folder_hasil / "02_ringkas_per_kelompok.csv", index=False)

# B. Tabel silang: baris x kolom menggunakan pivot_table
df_tahun_pilihan = df[df["tahun"].isin([2020, 2021])].copy()
df_tahun_pilihan["tahun"] = df_tahun_pilihan["tahun"].astype(int)

tabel = df_tahun_pilihan.pivot_table(
    index="rating",
    columns="tahun",
    values="show_id",
    aggfunc="count",
    fill_value=0
)

tabel["tumbuh"] = (
    (tabel[2021] / tabel[2020].replace(0, pd.NA)) - 1
)
tabel = tabel.reset_index()

print("\n=== LANGKAH 4B: TABEL SILANG (PIVOT TABLE RATING X TAHUN) ===")
print(tabel)
tabel.to_csv(folder_hasil / "03_tabel_silang_pivot.csv", index=False)

# ------------------------------------------------------------------------------
# LANGKAH 5: TREN & PERTUMBUHAN (PER BULAN, PCT_CHANGE, NLARGEST)
# ------------------------------------------------------------------------------
# A. Menyiapkan data untuk grafik tren per bulan
per_bulan = df.groupby(
    "bulan", as_index=False
)["show_id"].count().rename(columns={"show_id": "jumlah_tayangan"})

print("\n=== LANGKAH 5A: TREN PER BULAN (3 TERATAS) ===")
print(per_bulan.head(3))
per_bulan.to_csv(folder_hasil / "04_tren_per_bulan.csv", index=False)

# Mencari periode bulan paling tinggi menggunakan nlargest()
bulan_tertinggi = per_bulan.nlargest(5, "jumlah_tayangan")
print("\n=== 5 PERIODE BULAN PALING TINGGI ===")
print(bulan_tertinggi)
bulan_tertinggi.to_csv(folder_hasil / "05_periode_tertinggi.csv", index=False)

# B. Pertumbuhan antarperiode per tahun menggunakan pct_change()
per_tahun = (
    df.dropna(subset=["tahun"])
    .groupby("tahun")["show_id"]
    .count()
)
per_tahun.index = per_tahun.index.astype(int)

pertumbuhan = per_tahun.pct_change()

df_pertumbuhan = pd.DataFrame({
    "tahun": per_tahun.index,
    "jumlah_tayangan": per_tahun.values,
    "pertumbuhan": pertumbuhan.values.round(4)
})

print("\n=== LANGKAH 5B: PERTUMBUHAN ANTAR-TAHUN ===")
print(df_pertumbuhan)
df_pertumbuhan.to_csv(folder_hasil / "06_pertumbuhan_tahunan.csv", index=False)

# C. Peringkat negara dengan porsi tayangan terbesar menggunakan nlargest()
peringkat_negara = (
    df.groupby("country", as_index=False)["show_id"]
    .count()
    .rename(columns={"show_id": "jumlah_tayangan"})
    .nlargest(10, "jumlah_tayangan")
)
peringkat_negara["porsi_persen"] = (
    (peringkat_negara["jumlah_tayangan"] / total_tayangan) * 100
).round(2)

print("\n=== LANGKAH 5C: PERINGKAT 10 NEGARA TERBESAR ===")
print(peringkat_negara)
peringkat_negara.to_csv(folder_hasil / "07_peringkat_negara.csv", index=False)

print("\nSelesai! Seluruh tabel hasil analisis tersimpan di folder 'hasil_analisis'.")
