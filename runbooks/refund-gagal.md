# Runbook: Refund gagal terkirim

Gejala: status refund berhenti di "diproses" lebih dari 1x24 jam.

Langkah terverifikasi:
1. Cek status transaksi di payment gateway dengan ID pesanan.
2. Jika gateway menyatakan sukses tapi status internal belum berubah,
   jalankan rekonsiliasi manual untuk pesanan itu.
3. Jika gateway menolak (rekening tujuan tidak valid), minta data rekening
   baru ke pembeli lewat kanal resmi, jangan lewat chat pribadi.
4. Kirim ulang refund sekali; catat nomor referensi baru di tiket.
5. Kabari pembeli estimasi dana masuk 1-3 hari kerja.

Eskalasi: dua kali penolakan gateway untuk pesanan yang sama naik ke tim
keuangan dengan lampiran log gateway.
