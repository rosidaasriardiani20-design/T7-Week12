import sys
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QTableWidget, QTableWidgetItem, 
                             QComboBox, QPushButton, QLabel, QHeaderView, QFrame)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from data_loader import get_supermarket_data
from chart_widget import KanvasDashboard

class WindowUtamaDashboard(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("T7-week12: Supermarket Sales Dashboard")
        self.resize(1150, 700) # Proporsi dimensi adaptif
        
        # Memuat basis data mentah melalui modul pandas loader
        self.basis_data = get_supermarket_data()
        
        # Pembentukan Komponen Layout Utama
        widget_sentral = QWidget()
        self.setCentralWidget(widget_sentral)
        tata_letak_inti = QHBoxLayout(widget_sentral)
        

        # PANEL KIRI: Menu Kontrol Filter, Ringkasan KPI, & Tabel Data

        panel_kiri = QVBoxLayout()
        
        # Baris Filter Kategori Kota dan Tombol Refresh
        baris_kontrol = QHBoxLayout()
        label_filter = QLabel("Filter Cabang Kota:")
        label_filter.setFont(QFont("Arial", 10, QFont.Bold))
        
        self.pilihan_kota = QComboBox()
        self.pilihan_kota.addItem("Semua Kota")

        # Ekstraksi nama kota unik secara dinamis tanpa hardcode
        self.pilihan_kota.addItems(sorted(self.basis_data['City'].unique().tolist()))
        self.pilihan_kota.currentTextChanged.connect(self.proses_perubahan_filter)
        
        self.tombol_muat_ulang = QPushButton("Refresh Data")
        self.tombol_muat_ulang.clicked.connect(self.aksi_refresh)
        
        baris_kontrol.addWidget(label_filter)
        baris_kontrol.addWidget(self.pilihan_kota, stretch=2)
        baris_kontrol.addWidget(self.tombol_muat_ulang, stretch=1)
        panel_kiri.addLayout(baris_kontrol)
        
        # Baris Kartu Informasi Ringkasan (KPI Cards)
        baris_kpi = QHBoxLayout()
        
        # Kartu Pendapatan
        self.frame_pendapatan = QFrame()
        self.frame_pendapatan.setFrameShape(QFrame.StyledPanel)
        self.frame_pendapatan.setStyleSheet("background-color: #f8f9fa; border-radius: 5px;")
        self.text_pendapatan = QLabel("Total Revenue\n$0.00")
        self.text_pendapatan.setAlignment(Qt.AlignCenter)
        self.text_pendapatan.setFont(QFont("Arial", 11, QFont.Bold))
        layout_f1 = QVBoxLayout(self.frame_pendapatan)
        layout_f1.addWidget(self.text_pendapatan)
        
        # Kartu Kuantitas Logistik
        self.frame_kuantitas = QFrame()
        self.frame_kuantitas.setFrameShape(QFrame.StyledPanel)
        self.frame_kuantitas.setStyleSheet("background-color: #f8f9fa; border-radius: 5px;")
        self.text_kuantitas = QLabel("Total Volume Terjual\n0 Pcs")
        self.text_kuantitas.setAlignment(Qt.AlignCenter)
        self.text_kuantitas.setFont(QFont("Arial", 11, QFont.Bold))
        layout_f2 = QVBoxLayout(self.frame_kuantitas)
        layout_f2.addWidget(self.text_kuantitas)
        
        baris_kpi.addWidget(self.frame_pendapatan)
        baris_kpi.addWidget(self.frame_kuantitas)
        panel_kiri.addLayout(baris_kpi)
        
        # Komponen Tabel Data Raw (QTableWidget)
        self.tabel_data = QTableWidget()
        self.tabel_data.setColumnCount(6)
        self.tabel_data.setHorizontalHeaderLabels([
            "Invoice ID", "Kota", "Tipe Pelanggan", 
            "Kategori Produk", "Kuantitas", "Total Pembayaran"
        ])
        # Penyetelan kolom otomatis responsif mengikuti pelebaran window
        self.tabel_data.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        panel_kiri.addWidget(self.tabel_data)
        
        tata_letak_inti.addLayout(panel_kiri, stretch=3)
        
        # PANEL KANAN: Visualisasi Grafik Matplotlib Terintegrasi
        panel_kanan = QVBoxLayout()
        
        judul_grafik_panel = QLabel("Panel Grafik Analitik")
        judul_grafik_panel.setFont(QFont("Arial", 11, QFont.Bold))
        judul_grafik_panel.setAlignment(Qt.AlignCenter)
        panel_kanan.addWidget(judul_grafik_panel)
        
        # Memasang sub-widget kanvas visualisasi
        self.widget_kanvas = KanvasDashboard()
        panel_kanan.addWidget(self.widget_kanvas)
        
        # Tombol Ekspor Berkas Gambar PNG
        self.tombol_ekspor = QPushButton("Export Chart ke format PNG")
        self.tombol_ekspor.setStyleSheet(
            "background-color: #1e3d59; color: white; font-weight: bold; padding: 7px; border-radius: 4px;"
        )
        self.tombol_ekspor.clicked.connect(self.widget_kanvas.simpan_grafik_ke_png)
        panel_kanan.addWidget(self.tombol_ekspor)
        
        tata_letak_inti.addLayout(panel_kanan, stretch=2)
        
        # Memuat penyajian data perdana ke antarmuka aplikasi
        self.proses_perubahan_filter()
        
    def proses_perubahan_filter(self):
        """Fungsi interaktif penyaringan baris data, metrik KPI, tabel, dan grafik"""
        pilihan_aktif = self.pilihan_kota.currentText()
        
        # Proses Logika Saring Data Berdasarkan Seleksi User
        if pilihan_aktif == "Semua Kota":
            data_terfilter = self.basis_data
        else:
            data_terfilter = self.basis_data[self.basis_data['City'] == pilihan_aktif]
            
        # 1. Hitung Ulang Akumulasi Nilai Logistik (KPI Ringkasan)
        total_uang = data_terfilter['Total'].sum()
        total_barang = data_terfilter['Quantity'].sum()
        
        self.text_pendapatan.setText(f"Total Revenue\n${total_uang:,.2f}")
        self.text_kuantitas.setText(f"Total Volume Terjual\n{total_barang:,} Unit")
        
        # 2. Rendering Baris Data Ke QTableWidget
        self.tabel_data.setRowCount(0) # Reset baris lama agar bersih
        for urutan, (_, nilai_baris) in enumerate(data_terfilter.iterrows()):
            self.tabel_data.insertRow(urutan)
            self.tabel_data.setItem(urutan, 0, QTableWidgetItem(str(nilai_baris['Invoice ID'])))
            self.tabel_data.setItem(urutan, 1, QTableWidgetItem(str(nilai_baris['City'])))
            self.tabel_data.setItem(urutan, 2, QTableWidgetItem(str(nilai_baris['Customer Type'])))
            self.tabel_data.setItem(urutan, 3, QTableWidgetItem(str(nilai_baris['Product Line'])))
            self.tabel_data.setItem(urutan, 4, QTableWidgetItem(str(nilai_baris['Quantity'])))
            self.tabel_data.setItem(urutan, 5, QTableWidgetItem(f"${nilai_baris['Total']:.2f}"))
            
        # 3. Memicu Pembaruan Visual Pada Sumbu Kanvas Matplotlib
        self.widget_kanvas.gambar_ulang_grafik(data_terfilter)
        
    def aksi_refresh(self):
        """Fungsi tombol penyegar untuk mengembalikan posisi filter awal"""
        self.basis_data = get_supermarket_data()
        self.pilihan_kota.setCurrentIndex(0) # Mengembalikan drop-down ke indeks 0 ('Semua Kota')
        self.proses_perubahan_filter()

if __name__ == "__main__":
    aplikasi = QApplication(sys.argv)
    # Memilih gaya penampilan UI bawaan Qt 'Fusion' agar rapi lintas platform OS
    aplikasi.setStyle("Fusion")
    
    jendela_program = WindowUtamaDashboard()
    jendela_program.show()
    sys.exit(aplikasi.exec())