#!/usr/bin/env python3
"""
=================================================
  APLIKASI CETAK STRUK KASIR - Thermal Printer
  Menggunakan Library python-escpos
=================================================
Cara install:
  pip install python-escpos

Cara jalankan:
  python struk_kasir.py
"""

from datetime import datetime

# ─── Cek & Import Library ───────────────────────────────────────────────────

try:
    from escpos.printer import Usb, Network, Serial
    ESCPOS_AVAILABLE = True
except ImportError:
    ESCPOS_AVAILABLE = False
    print("⚠️  Library 'python-escpos' belum terinstal.")
    print("   Jalankan: pip install python-escpos\n")


# ─── Konfigurasi Printer ────────────────────────────────────────────────────
# Pilih salah satu mode printer di bawah ini.
# Komentari/hapus komentar sesuai jenis printer Anda.

PRINTER_MODE = "demo"   # Ganti ke "usb", "network", atau "serial" sesuai printer Anda

# --- USB (paling umum untuk thermal printer) ---
USB_VENDOR_ID  = 0x0416   # Ganti dengan Vendor ID printer Anda
USB_PRODUCT_ID = 0x5011   # Ganti dengan Product ID printer Anda

# --- Network (WiFi/LAN) ---
NETWORK_HOST = "192.168.1.100"  # Ganti dengan IP printer Anda
NETWORK_PORT = 9100

# --- Serial/COM (kabel serial) ---
SERIAL_PORT = "/dev/ttyUSB0"    # Windows: "COM3", Linux/Mac: "/dev/ttyUSB0"
SERIAL_BAUD = 9600


# ─── Fungsi Koneksi Printer ─────────────────────────────────────────────────

def buat_printer():
    """Membuat koneksi ke printer sesuai mode yang dipilih."""
    if PRINTER_MODE == "demo":
        return None  # Mode demo: hanya print ke terminal
    
    if not ESCPOS_AVAILABLE:
        print("❌ Library python-escpos tidak tersedia. Jalankan dalam mode demo.")
        return None
    
    try:
        if PRINTER_MODE == "usb":
            p = Usb(USB_VENDOR_ID, USB_PRODUCT_ID)
            print("✅ Printer USB terhubung.")
        elif PRINTER_MODE == "network":
            p = Network(NETWORK_HOST, NETWORK_PORT)
            print("✅ Printer Network terhubung.")
        elif PRINTER_MODE == "serial":
            p = Serial(SERIAL_PORT, baudrate=SERIAL_BAUD)
            print("✅ Printer Serial terhubung.")
        else:
            print("❌ Mode printer tidak dikenal. Gunakan: usb, network, serial, atau demo.")
            return None
        return p
    except Exception as e:
        print(f"❌ Gagal terhubung ke printer: {e}")
        print("   Pastikan printer terhubung dan driver sudah terpasang.")
        return None


# ─── Kelas Struk Kasir ──────────────────────────────────────────────────────

class StrukKasir:
    LEBAR = 32  # Lebar karakter untuk printer 58mm (32 char) atau 80mm (48 char)

    def __init__(self):
        self.nama_toko    = ""
        self.alamat_toko  = ""
        self.no_telp      = ""
        self.kasir        = ""
        self.daftar_produk = []  # List of dict: {nama, harga, qty}

    # ── Input Data ──────────────────────────────────────────────────────────

    def input_info_toko(self):
        """Meminta input informasi toko dari pengguna."""
        print("\n" + "─"*40)
        print("  📋  INFORMASI TOKO")
        print("─"*40)
        self.nama_toko   = input("Nama Toko   : ").strip() or "Toko Saya"
        self.alamat_toko = input("Alamat      : ").strip() or "Jl. Contoh No. 1"
        self.no_telp     = input("No. Telp    : ").strip() or "08xx-xxxx-xxxx"
        self.kasir       = input("Nama Kasir  : ").strip() or "Kasir"

    def input_produk(self):
        """Meminta input daftar produk yang dibeli."""
        print("\n" + "─"*40)
        print("  🛒  DAFTAR PRODUK")
        print("─"*40)
        print("Masukkan produk yang dibeli. Ketik 'selesai' jika sudah.\n")

        nomor = 1
        while True:
            print(f"  Produk ke-{nomor}:")
            nama = input("    Nama produk  : ").strip()
            if nama.lower() in ("selesai", "q", "exit", ""):
                if not self.daftar_produk:
                    print("  ⚠️  Minimal 1 produk harus dimasukkan!\n")
                    continue
                break
            
            # Input harga dengan validasi
            while True:
                try:
                    harga = float(input("    Harga satuan : Rp ").replace(",", "."))
                    if harga < 0:
                        raise ValueError
                    break
                except ValueError:
                    print("    ⚠️  Harga tidak valid. Masukkan angka positif.")
            
            # Input qty dengan validasi
            while True:
                try:
                    qty = int(input("    Jumlah (qty) : "))
                    if qty <= 0:
                        raise ValueError
                    break
                except ValueError:
                    print("    ⚠️  Jumlah tidak valid. Masukkan angka bulat positif.")

            self.daftar_produk.append({
                "nama" : nama,
                "harga": harga,
                "qty"  : qty,
                "total": harga * qty
            })
            print(f"    ✅ Ditambahkan: {nama} x{qty} = Rp {harga * qty:,.0f}\n")
            nomor += 1

    def input_pembayaran(self, grand_total):
        """Meminta jumlah uang yang dibayarkan."""
        print("\n" + "─"*40)
        print("  💵  PEMBAYARAN")
        print("─"*40)
        print(f"  Total yang harus dibayar: Rp {grand_total:,.0f}")
        while True:
            try:
                bayar = float(input("  Uang yang dibayar: Rp ").replace(",", "."))
                if bayar < grand_total:
                    print(f"  ⚠️  Pembayaran kurang! Kurang Rp {grand_total - bayar:,.0f}")
                else:
                    break
            except ValueError:
                print("  ⚠️  Input tidak valid. Masukkan angka.")
        kembalian = bayar - grand_total
        return bayar, kembalian

    # ── Kalkulasi ────────────────────────────────────────────────────────────

    def hitung_subtotal(self):
        return sum(p["total"] for p in self.daftar_produk)

    def hitung_pajak(self, subtotal, persen=11):
        return subtotal * (persen / 100)

    def hitung_diskon(self, subtotal, persen=0):
        return subtotal * (persen / 100)

    # ── Format Teks ──────────────────────────────────────────────────────────

    def _garis(self, karakter="-"):
        return karakter * self.LEBAR

    def _tengah(self, teks):
        return teks.center(self.LEBAR)

    def _kiri_kanan(self, kiri, kanan, total_lebar=None):
        """Buat teks rata kiri-kanan (seperti label: harga)."""
        lebar = total_lebar or self.LEBAR
        spasi = lebar - len(kiri) - len(kanan)
        if spasi < 1:
            spasi = 1
        return kiri + " " * spasi + kanan

    def _format_rupiah(self, angka):
        return f"Rp {angka:,.0f}"

    # ── Buat Teks Struk ──────────────────────────────────────────────────────

    def buat_teks_struk(self, bayar, kembalian, persen_pajak=0, persen_diskon=0):
        """Membuat teks struk lengkap sebagai list of lines."""
        subtotal  = self.hitung_subtotal()
        diskon    = self.hitung_diskon(subtotal, persen_diskon)
        pajak     = self.hitung_pajak(subtotal - diskon, persen_pajak)
        total     = subtotal - diskon + pajak

        sekarang  = datetime.now()
        no_struk  = sekarang.strftime("INV-%Y%m%d-%H%M%S")

        baris = []
        baris.append(self._garis("="))
        baris.append(self._tengah(self.nama_toko.upper()))
        baris.append(self._tengah(self.alamat_toko))
        baris.append(self._tengah(f"Telp: {self.no_telp}"))
        baris.append(self._garis("="))
        baris.append(f"No  : {no_struk}")
        baris.append(f"Tgl : {sekarang.strftime('%d-%m-%Y  %H:%M:%S')}")
        baris.append(f"Ksr : {self.kasir}")
        baris.append(self._garis("-"))

        # Daftar produk
        for p in self.daftar_produk:
            # Nama produk (potong jika terlalu panjang)
            nama = p["nama"][:self.LEBAR]
            baris.append(nama)
            detail_kiri  = f"  {p['qty']} x {self._format_rupiah(p['harga'])}"
            detail_kanan = self._format_rupiah(p["total"])
            baris.append(self._kiri_kanan(detail_kiri, detail_kanan))

        baris.append(self._garis("-"))

        # Subtotal, diskon, pajak, total
        baris.append(self._kiri_kanan("Subtotal", self._format_rupiah(subtotal)))
        if persen_diskon > 0:
            baris.append(self._kiri_kanan(f"Diskon ({persen_diskon}%)", f"-{self._format_rupiah(diskon)}"))
        if persen_pajak > 0:
            baris.append(self._kiri_kanan(f"Pajak ({persen_pajak}%)", self._format_rupiah(pajak)))
        
        baris.append(self._garis("="))
        baris.append(self._kiri_kanan("TOTAL", self._format_rupiah(total)))
        baris.append(self._garis("="))
        baris.append(self._kiri_kanan("Bayar", self._format_rupiah(bayar)))
        baris.append(self._kiri_kanan("Kembali", self._format_rupiah(kembalian)))
        baris.append(self._garis("-"))
        baris.append("")
        baris.append(self._tengah("Terima kasih!"))
        baris.append(self._tengah("Selamat berbelanja kembali"))
        baris.append("")
        baris.append(self._garis("="))

        return baris, total

    # ── Cetak ke Terminal (Demo) ──────────────────────────────────────────────

    def preview_struk(self, baris):
        """Tampilkan struk di terminal sebagai preview."""
        print("\n")
        print("━"*42)
        print("  📄  PREVIEW STRUK")
        print("━"*42)
        for b in baris:
            print(f"  {b}")
        print("━"*42)

    # ── Cetak ke Printer Thermal ──────────────────────────────────────────────

    def cetak_ke_printer(self, printer, baris):
        """Kirim struk ke printer thermal via ESC/POS."""
        try:
            # Header toko dengan teks besar
            printer.set(align="center", bold=True, double_height=True, double_width=True)
            printer.text(self.nama_toko.upper() + "\n")

            printer.set(align="center", bold=False, double_height=False, double_width=False)
            printer.text(self.alamat_toko + "\n")
            printer.text(f"Telp: {self.no_telp}\n")

            # Cetak semua baris struk (skip 3 baris header yang sudah dicetak)
            printer.set(align="left")
            for b in baris[5:]:   # mulai dari baris ke-5 (setelah header)
                printer.text(b + "\n")

            # Potong kertas
            printer.cut()
            print("✅ Struk berhasil dicetak!")
        except Exception as e:
            print(f"❌ Gagal mencetak: {e}")


# ─── Fungsi Utama ────────────────────────────────────────────────────────────

def tanya_iya_tidak(pertanyaan):
    jawab = input(f"{pertanyaan} (y/n): ").strip().lower()
    return jawab == "y"

def main():
    print("\n" + "="*42)
    print("  🧾  APLIKASI CETAK STRUK KASIR")
    print("       Thermal Printer - ESC/POS")
    print("="*42)

    if PRINTER_MODE == "demo":
        print("\n  ℹ️  Mode: DEMO (cetak ke terminal)")
        print("  Ubah PRINTER_MODE di kode untuk mencetak ke printer fisik.\n")
    else:
        print(f"\n  ℹ️  Mode: {PRINTER_MODE.upper()}\n")

    struk = StrukKasir()

    # 1. Input info toko
    struk.input_info_toko()

    # 2. Input produk
    struk.input_produk()

    # 3. Tanya pajak & diskon
    print("\n" + "─"*40)
    print("  🔧  PENGATURAN TAMBAHAN")
    print("─"*40)
    
    persen_pajak = 0
    if tanya_iya_tidak("  Tambahkan pajak (PPN)?"):
        while True:
            try:
                persen_pajak = float(input("  Persentase pajak (contoh: 11): "))
                break
            except ValueError:
                print("  ⚠️  Masukkan angka.")

    persen_diskon = 0
    if tanya_iya_tidak("  Tambahkan diskon?"):
        while True:
            try:
                persen_diskon = float(input("  Persentase diskon (contoh: 10): "))
                break
            except ValueError:
                print("  ⚠️  Masukkan angka.")

    # 4. Hitung grand total sementara untuk pembayaran
    subtotal = struk.hitung_subtotal()
    diskon   = struk.hitung_diskon(subtotal, persen_diskon)
    pajak    = struk.hitung_pajak(subtotal - diskon, persen_pajak)
    grand_total = subtotal - diskon + pajak

    # 5. Input pembayaran
    bayar, kembalian = struk.input_pembayaran(grand_total)

    # 6. Buat teks struk
    baris_struk, _ = struk.buat_teks_struk(bayar, kembalian, persen_pajak, persen_diskon)

    # 7. Preview di terminal
    struk.preview_struk(baris_struk)

    # 8. Cetak ke printer (jika bukan mode demo)
    if PRINTER_MODE != "demo":
        if tanya_iya_tidak("\n  Cetak struk ke printer?"):
            printer = buat_printer()
            if printer:
                struk.cetak_ke_printer(printer, baris_struk)
    else:
        print("\n  ℹ️  Mode demo: struk hanya ditampilkan di layar.")
        print("  Ubah PRINTER_MODE='usb' (atau lainnya) untuk cetak ke printer.\n")

    print("\n✅ Selesai. Terima kasih telah menggunakan aplikasi ini!\n")


# ─── Entry Point ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    main()