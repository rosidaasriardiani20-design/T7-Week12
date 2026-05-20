# =================================================================
# Nama  : [Isi Nama Kamu]
# NIM   : [Isi NIM Kamu]
# Kelas : [Isi Kelas Kamu]
# Tugas : Tugas 6 - Visualisasi Data Dashboard PySide6 (Chart Widget)
# =================================================================

from PySide6.QtWidgets import QWidget, QVBoxLayout, QFileDialog, QMessageBox
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

class KanvasDashboard(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Inisialisasi Layout penampung widget grafik
        self.layout_grafik = QVBoxLayout(self)
        self.layout_grafik.setContentsMargins(0, 0, 0, 0)
        
        # Konfigurasi Figure Matplotlib (Satu bidang berisi dua sumbu grafik)
        self.fig = Figure(figsize=(5, 7), dpi=100)
        self.canvas = FigureCanvas(self.fig)
        self.layout_grafik.addWidget(self.canvas)
        
        # Plot 1: Bagian Atas, Plot 2: Bagian Bawah
        self.sub_plot_batang = self.fig.add_subplot(211)
        self.sub_plot_lingkaran = self.fig.add_subplot(212)
        
    def gambar_ulang_grafik(self, data_terfilter):
        """Membersihkan sumbu lama dan menggambar grafik baru sesuai filter aktif"""
        self.sub_plot_batang.clear()
        self.sub_plot_lingkaran.clear()
        
        if data_terfilter.empty:
            self.canvas.draw()
            return
            
        # --- GRAFIK 1: DIAGRAM BATANG HORIZONTAL (Total Penjualan per Kategori Produk) ---
        grup_produk = data_terfilter.groupby('Product Line')['Total'].sum().sort_values()
        warna_batang = ['#2b5c8f', '#4682b4', '#6baed6', '#9ecae1', '#c6dbef', '#deebf7']
        
        grup_produk.plot(kind='barh', ax=self.sub_plot_batang, color=warna_batang[:len(grup_produk)])
        self.sub_plot_batang.set_title("Total Penjualan per Lini Produk ($)", fontsize=9, fontweight='bold')
        self.sub_plot_batang.set_xlabel("Total Akumulasi ($)", fontsize=8)
        self.sub_plot_batang.set_ylabel("")
        self.sub_plot_batang.tick_params(labelsize=8)
        
        # --- GRAFIK 2: DIAGRAM LINGKARAN / PIE CHART (Proporsi Metode Pembayaran) ---
        hitung_pembayaran = data_terfilter['Payment'].value_counts()
        warna_pie = ['#ff9999', '#66b3ff', '#99ff99']
        
        self.sub_plot_lingkaran.pie(
            hitung_pembayaran, 
            labels=hitung_pembayaran.index, 
            autopct='%1.1f%%', 
            startangle=140, 
            colors=warna_pie[:len(hitung_pembayaran)],
            textprops={'fontsize': 8}
        )
        self.sub_plot_lingkaran.set_title("Proporsi Metode Pembayaran", fontsize=9, fontweight='bold')
        
        # Menyeimbangkan spasi tata letak agar tidak tumpang tindih saat window di-resize
        self.fig.tight_layout()
        self.canvas.draw()
        
    def simpan_grafik_ke_png(self):
        """Menyimpan visualisasi aktif ke dalam direktori lokal berupa berkas gambar PNG"""
        opsi_simpan, _ = QFileDialog.getSaveFileName(
            self, "Simpan Grafik Sebagai", "grafik_dashboard.png", "PNG Image (*.png)"
        )
        if opsi_simpan:
            try:
                self.fig.savefig(opsi_simpan, bbox_inches='tight', dpi=300)
                QMessageBox.information(self, "Berhasil", f"Gambar PNG berhasil disimpan ke:\n{opsi_simpan}")
            except Exception as kendala:
                QMessageBox.critical(self, "Gagal", f"Gagal mengekspor file gambar:\n{str(kendala)}")