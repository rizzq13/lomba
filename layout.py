"""
layout.py — Konfigurasi Ukuran & Posisi Semua Elemen Visual

Edit file ini untuk mengatur:
- Ukuran & posisi Station (dapur: Fryer, Kolak, Es Buah)
- Posisi & skala Piring (Plate)
- Posisi Pelanggan (Customer)
- Ukuran ikon Makanan di atas piring

Format STATION     : (center_x, center_y, lebar, tinggi)
Format PLATE/CUSTOMER : (center_x, center_y, skala)
"""

# =============================================================================
#  STATIONS (Meja Memasak)
#  Format: (center_x, center_y, lebar_sprite, tinggi_sprite)
#  Ubah center_x / center_y untuk memindah posisi.
#  Ubah lebar/tinggi untuk memperbesar/perkecil (keduanya sebaiknya sama).
# =============================================================================

LAYOUT_STATION_FRYER = dict(
    x      = 1100,    # posisi horizontal (dari kiri layar)
    y      = 210,    # posisi vertikal   (dari bawah layar)
    width  = 60,    # lebar sprite dalam piksel
    height = 60,    # tinggi sprite dalam piksel
)

LAYOUT_STATION_KOLAK = dict(
    x      = 400,
    y      = 220,
    width  = 50,
    height = 50,
)

LAYOUT_STATION_DISPENSER = dict(
    x      = 1000,
    y      = 400,
    width  = 60,
    height = 60,
)


# =============================================================================
#  PLATES (Piring di Meja)
#  Tambah atau hapus tuple untuk mengubah jumlah piring.
#  Format setiap piring: (center_x, center_y)
#  Skala semua piring diatur oleh PLATE_SCALE di bawah.
# =============================================================================

LAYOUT_PLATES = [
    (600, 190),   # Piring 1 (kiri)
    (700, 190),   # Piring 2 (tengah)
    (800, 190),   # Piring 3 (kanan)
]

PLATE_SCALE = 0.20  # 1.0 = ukuran asli gambar; 0.5 = setengahnya


# =============================================================================
#  CUSTOMERS (Pelanggan)
#  Jumlah slot harus sama dengan MAX_ACTIVE_CUSTOMERS di constants.py.
#  Format setiap slot: (center_x, center_y)
#  Skala semua pelanggan diatur oleh CUSTOMER_SCALE di bawah.
# =============================================================================

LAYOUT_CUSTOMERS = [
    (230, 400),  # Slot pelanggan 1 (kiri)
    (540, 400),  # Slot pelanggan 2 (tengah)
    (850, 400),  # Slot pelanggan 3 (kanan)
]

CUSTOMER_SCALE = 0.4  # 1.0 = ukuran asli gambar


# =============================================================================
#  FOOD ICONS (Ikon makanan di atas piring & di balon order pelanggan)
# =============================================================================

FOOD_ICON_SIZE = 32     # ukuran ikon makanan (piksel) di atas piring
ORDER_ICON_SIZE = 36    # ukuran ikon di balon percakapan pelanggan
