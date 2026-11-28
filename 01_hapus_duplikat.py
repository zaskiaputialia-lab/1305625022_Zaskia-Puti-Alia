# import library yang dibutuhkan
import pandas as pd
from pathlib import Path

# membaca file data
df = pd.read_csv(Path("data") / "netflix_titles.csv", sep=",")

#HAPUS DUPLIKAT DATA 

# cek duplikat data
jumlah_duplikat_data = df.duplicated().sum()
print(f"jumlah duplikat data = {jumlah_duplikat_data}")

# menghapus duplikat data
df = df.drop_duplicates()

# validasi duplikat data
jumlah_duplikat_data = df.duplicated().sum()
print(f"jumlah duplikat data setelah dihapus = {jumlah_duplikat_data}")

# simpan hasil tahap 1 ke folder data
df.to_csv(Path("data") / "netflix_bersih_1.csv", index=False)
print("File netflix_bersih_1.csv berhasil disimpan di folder data!")