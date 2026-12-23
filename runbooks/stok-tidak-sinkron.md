# Runbook: Stok tidak sinkron antar kanal

Gejala: stok di marketplace berbeda dari stok gudang, pesanan masuk untuk
barang yang sebenarnya habis.

Langkah terverifikasi:
1. Bekukan sinkronisasi otomatis kanal yang bermasalah.
2. Bandingkan SKU satu per satu; catat selisih dan waktu terakhir sinkron.
3. Jadikan stok gudang sumber kebenaran, dorong ulang stok ke kanal.
4. Nyalakan lagi sinkronisasi, pantau 15 menit untuk selisih baru.
5. Untuk pesanan yang terlanjur masuk: hubungi pembeli, tawarkan pengganti
   atau refund penuh sebelum batas kirim.

Eskalasi: selisih berulang pada SKU yang sama dalam 24 jam berarti bug
integrasi; kumpulkan log sinkronisasi dan naikkan ke tim platform.
