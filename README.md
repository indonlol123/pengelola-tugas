# Pengelola Tugas

Aplikasi CLI sederhana berbahasa Indonesia untuk mengelola daftar tugas harian. Dibuat dengan Python dan hanya memakai pustaka standar, jadi tidak perlu menginstal apa pun.

## Fitur

- Tambah tugas dengan prioritas (rendah / sedang / tinggi) dan tenggat
- Daftar tugas diurutkan berdasarkan prioritas, lengkap dengan penanda tenggat yang sudah lewat, hari ini, atau besok
- Tandai tugas selesai dan hapus tugas (dengan konfirmasi)
- Statistik ringkas: total, selesai, belum selesai, tenggat lewat, dan progress

## Cara pakai

```bash
python main.py tambah "Belajar Metodologi Penelitian" --prioritas tinggi --tenggat 2026-12-10
python main.py tambah "Beli buku catatan"
python main.py daftar
python main.py daftar --belum
python main.py selesai 1
python main.py hapus 2
python main.py statistik
```

Semua tugas tersimpan di file `tugas.json` di folder yang sama, jadi datanya tetap ada walau program ditutup.

## Contoh keluaran

```
$ python main.py daftar
 ID  P  Status    Tenggat     Judul
----------------------------------------------------------------------
  1  !  Belum     2026-12-10  Belajar Metodologi Penelitian
  2  =  Belum     -           Beli buku catatan

$ python main.py statistik
Total tugas   : 2
Selesai       : 0
Belum selesai : 2
Tenggat lewat  : 0
Progress      : 0%
```

Keterangan kolom `P`: `!` = prioritas tinggi, `=` = sedang, `v` = rendah.

## Kebutuhan

- Python 3.10 atau lebih baru

## Versi Android

Pengelola Tugas juga tersedia sebagai aplikasi Android. Unduh APK dari [GitHub Releases](https://github.com/indonlol123/pengelola-tugas/releases/latest), lalu pasang berkas `pengelola-tugas-v1.0.0.apk`. Kode sumber Android dan cara build ulang ada di folder [`android/`](android/).
