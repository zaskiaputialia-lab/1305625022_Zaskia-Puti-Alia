# import library yang dibutuhkan
import pandas as pd
from pathlib import Path

# membaca data hasil tahap 1
df = pd.read_csv(Path("data") / "netflix_bersih_1.csv")

# standarisasi penamaan teks
kolom_teks = ["type", "title", "director", "country", "rating"]

for kolom in kolom_teks:
    # menghapus spasi berlebih dan menyeragamkan huruf kapital
    df[kolom] = df[kolom].str.strip().str.title()

# simpan hasil tahap 2 ke folder data
df.to_csv(Path("data") / "netflix_bersih_2.csv", index=False)
print("File netflix_bersih_2.csv berhasil disimpan di folder data!")
