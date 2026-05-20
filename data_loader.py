# Nama  : Rosida Asri
# NIM   : F1D02410142
# Kelas : Pemrograman Visual-C
# Tugas : Tugas 6 - Visualisasi Data Dashboard PySide6 (Data Loader)

import pandas as pd
import numpy as np
import os

def get_supermarket_data():
    file_name = "supermarket_sales.csv"
    
    # Jika file csv hasil download Kaggle ada, sistem akan membaca file tersebut
    if os.path.exists(file_name):
        return pd.read_csv(file_name)
    
    # Jika belum ada, sistem otomatis membuat data awal (>50 baris) sesuai struktur Kaggle
    # Hal ini agar program langsung bisa dijalankan tanpa error di awal.
    print(f"File {file_name} tidak ditemukan. Membuat data simulasi standar Kaggle...")
    np.random.seed(45)
    total_baris = 60
    
    data_kamus = {
        'Invoice ID': [f"INV-{np.random.randint(100000, 999999)}" for _ in range(total_baris)],
        'Branch': np.random.choice(['A', 'B', 'C'], total_baris),
        'City': np.random.choice(['Yangon', 'Mandalay', 'Naypyitaw'], total_baris),
        'Customer Type': np.random.choice(['Member', 'Normal'], total_baris),
        'Gender': np.random.choice(['Female', 'Male'], total_baris),
        'Product Line': np.random.choice([
            'Electronic accessories', 'Fashion accessories', 
            'Food and beverages', 'Health and beauty', 
            'Home and lifestyle', 'Sports and travel'
        ], total_baris),
        'Unit Price': np.round(np.random.uniform(15, 95, total_baris), 2),
        'Quantity': np.random.randint(1, 10, total_baris),
        'Payment': np.random.choice(['Ewallet', 'Cash', 'Credit card'], total_baris),
        'Rating': np.round(np.random.uniform(4.0, 10.0, total_baris), 1)
    }
    
    df = pd.DataFrame(data_kamus)
    
    # Perhitungan manual matematika dasar untuk kolom akumulasi keuangan
    df['Tax 5%'] = np.round(df['Unit Price'] * df['Quantity'] * 0.05, 2)
    df['Total'] = np.round((df['Unit Price'] * df['Quantity']) + df['Tax 5%'], 2)
    
    # Simpan otomatis ke file lokal csv
    df.to_csv(file_name, index=False)
    return df