# Runbook: Label kurir tidak tercetak

Gejala: label pengiriman gagal tercetak, printer diam, atau hasil cetak kosong.

Langkah terverifikasi:
1. Cek antrean cetak; batalkan job yang macet lebih dari 2 menit.
2. Pastikan ukuran kertas label 100x150 mm dan orientasi portrait.
3. Restart layanan print spooler, lalu cetak ulang satu label uji.
4. Jika masih kosong, ganti kabel USB / pindah port, ulangi label uji.
5. Catat hasil di tiket; jangan cetak ulang massal sebelum label uji bersih.

Eskalasi: jika tiga label uji berturut-turut kosong setelah ganti port,
tandai printer rusak dan alihkan ke printer cadangan.
