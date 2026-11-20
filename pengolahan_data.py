import pandas as pd

# ==========================================
# 1. INPUT DAN PEMBACAAN DATA
# ==========================================
df = pd.read_csv("netflix_titles.csv", sep=",")
print("Ukuran data awal (baris, kolom):", df.shape)
print("\n5 Baris Pertama:")
print(df.head())

# ==========================================
# 2. PEMBERSIHAN DATA (DATA CLEANSING)
# ==========================================
# a. Cek jumlah sel kosong awal
print("\nJumlah sel kosong sebelum dibersihkan:")
print(df.isna().sum())

# b. Menghapus spasi berlebih pada kolom-kolom teks utama
kolom_teks = ["type", "title", "director", "cast", "country", "rating", "duration", "listed_in"]
for kolom in kolom_teks:
    df[kolom] = df[kolom].str.strip()

# c. Menghapus baris yang ganda (duplikat)
df = df.drop_duplicates()

# d. Menyehatkan sel kosong (mengisi yang kosong banyak & menghapus yang kosong sedikit)
df["director"] = df["director"].fillna("Unknown")
df["cast"] = df["cast"].fillna("Unknown")
df["country"] = df["country"].fillna("Unknown")
df = df.dropna(subset=["date_added", "rating", "duration"])

# e. Cek ringkasan statistik kolom numerik (memastikan tidak ada anomali/angka negatif)
print("\nRingkasan statistik kolom numerik:")
print(df.describe())

# f. Cek ulang kesehatan data akhir & simpan hasil bersih
print("\nJumlah sel kosong setelah dibersihkan:")
print(df.isna().sum())
print("Ukuran data akhir setelah bersih:", df.shape)

df.to_csv("netflix_titles_bersih.csv", index=False)
print("\nSelesai! File bersih tersimpan sebagai 'netflix_titles_bersih.csv'")