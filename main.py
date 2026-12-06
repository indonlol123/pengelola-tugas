#!/usr/bin/env python3
"""Pengelola Tugas — CLI sederhana berbahasa Indonesia.

Simpan daftar tugas di file JSON, lengkap dengan prioritas dan tenggat.
Hanya memakai pustaka standar Python, jadi tidak perlu instal apa pun.

Penggunaan:
    python main.py tambah "Belajar Metpen" --prioritas tinggi --tenggat 2026-12-10
    python main.py daftar
    python main.py daftar --belum
    python main.py selesai 1
    python main.py hapus 2
    python main.py statistik
"""

import argparse
import json
import sys
from datetime import date
from pathlib import Path

FILE_TUGAS = Path(__file__).with_name("tugas.json")

PRIORITAS = ("rendah", "sedang", "tinggi")
IKON_PRIORITAS = {"rendah": "v", "sedang": "=", "tinggi": "!"}


def muat_tugas():
    """Baca daftar tugas dari file JSON. Kembalikan list (kosong bila belum ada)."""
    if not FILE_TUGAS.exists():
        return []
    try:
        data = json.loads(FILE_TUGAS.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as err:
        print(f"Gagal membaca {FILE_TUGAS}: {err}", file=sys.stderr)
        sys.exit(1)
    if not isinstance(data, list):
        print(f"Isi {FILE_TUGAS} rusak: harus berupa daftar tugas.", file=sys.stderr)
        sys.exit(1)
    return data


def simpan_tugas(tugas):
    """Tulis daftar tugas ke file JSON."""
    FILE_TUGAS.write_text(
        json.dumps(tugas, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def id_berikutnya(tugas):
    """Nomor ID baru = ID terbesar yang ada + 1."""
    return max((t["id"] for t in tugas), default=0) + 1


def validasi_tanggal(teks):
    """Periksa format YYYY-MM-DD. Kembalikan teks bila valid, None bila kosong."""
    if not teks:
        return None
    try:
        date.fromisoformat(teks)
    except ValueError:
        print(f"Tenggat tidak valid: {teks!r}. Pakai format YYYY-MM-DD.", file=sys.stderr)
        sys.exit(1)
    return teks


def status_tenggat(tugas):
    """Keterangan tenggat: 'lewat', 'hari ini', 'besok', atau ''."""
    tenggat = tugas.get("tenggat")
    if not tenggat or tugas.get("selesai"):
        return ""
    try:
        selisih = (date.fromisoformat(tenggat) - date.today()).days
    except ValueError:
        return ""
    if selisih < 0:
        return "LEWAT"
    if selisih == 0:
        return "HARI INI"
    if selisih == 1:
        return "BESOK"
    return ""


def tambah(args):
    tugas = muat_tugas()
    baru = {
        "id": id_berikutnya(tugas),
        "judul": args.judul,
        "prioritas": args.prioritas,
        "tenggat": validasi_tanggal(args.tenggat),
        "selesai": False,
        "dibuat": date.today().isoformat(),
    }
    tugas.append(baru)
    simpan_tugas(tugas)
    print(f"Tugas #{baru['id']} ditambahkan: {baru['judul']}")


def daftar(args):
    tugas = muat_tugas()
    if args.belum:
        tugas = [t for t in tugas if not t["selesai"]]
    elif args.selesai:
        tugas = [t for t in tugas if t["selesai"]]

    if not tugas:
        print("Belum ada tugas. Tambah dengan: python main.py tambah \"Judul tugas\"")
        return

    urutan = {"tinggi": 0, "sedang": 1, "rendah": 2}
    tugas.sort(key=lambda t: (t["selesai"], urutan[t["prioritas"]], t["id"]))

    print(f"{'ID':>3}  {'P':1}  {'Status':8}  {'Tenggat':10}  Judul")
    print("-" * 70)
    for t in tugas:
        ikon = IKON_PRIORITAS[t["prioritas"]]
        status = "Selesai" if t["selesai"] else "Belum"
        tenggat = t["tenggat"] or "-"
        keterangan = status_tenggat(t)
        baris = f"{t['id']:>3}  {ikon:1}  {status:8}  {tenggat:10}  {t['judul']}"
        if keterangan:
            baris += f"  [{keterangan}]"
        print(baris)


def cari_tugas(tugas, nomor):
    for t in tugas:
        if t["id"] == nomor:
            return t
    print(f"Tidak ada tugas dengan ID {nomor}.", file=sys.stderr)
    sys.exit(1)


def selesai(args):
    tugas = muat_tugas()
    t = cari_tugas(tugas, args.id)
    if t["selesai"]:
        print(f"Tugas #{t['id']} sudah selesai sebelumnya.")
        return
    t["selesai"] = True
    simpan_tugas(tugas)
    print(f"Tugas #{t['id']} ditandai selesai: {t['judul']}")


def hapus(args):
    tugas = muat_tugas()
    t = cari_tugas(tugas, args.id)
    if not args.ya:
        jawab = input(f"Hapus tugas #{t['id']} ({t['judul']})? [y/N] ").strip().lower()
        if jawab not in ("y", "ya"):
            print("Dibatalkan.")
            return
    tugas = [x for x in tugas if x["id"] != t["id"]]
    simpan_tugas(tugas)
    print(f"Tugas #{t['id']} dihapus: {t['judul']}")


def statistik(_args):
    tugas = muat_tugas()
    total = len(tugas)
    selesai = sum(1 for t in tugas if t["selesai"])
    belum = total - selesai
    lewat = sum(1 for t in tugas if status_tenggat(t) == "LEWAT")
    print(f"Total tugas   : {total}")
    print(f"Selesai       : {selesai}")
    print(f"Belum selesai : {belum}")
    print(f"Tenggat lewat  : {lewat}")
    if total:
        print(f"Progress      : {selesai * 100 // total}%")


def buat_parser():
    parser = argparse.ArgumentParser(
        prog="pengelola-tugas",
        description="Pengelola daftar tugas sederhana berbahasa Indonesia.",
    )
    sub = parser.add_subparsers(dest="perintah", required=True)

    p_tambah = sub.add_parser("tambah", help="Tambah tugas baru.")
    p_tambah.add_argument("judul", help="Judul tugas.")
    p_tambah.add_argument("--prioritas", choices=PRIORITAS, default="sedang",
                          help="Prioritas tugas (default: sedang).")
    p_tambah.add_argument("--tenggat", metavar="YYYY-MM-DD",
                          help="Tenggat tugas, contoh: 2026-12-10.")
    p_tambah.set_defaults(fungsi=tambah)

    p_daftar = sub.add_parser("daftar", help="Tampilkan daftar tugas.")
    p_daftar.add_argument("--belum", action="store_true",
                          help="Hanya tugas yang belum selesai.")
    p_daftar.add_argument("--selesai", action="store_true",
                          help="Hanya tugas yang sudah selesai.")
    p_daftar.set_defaults(fungsi=daftar)

    p_selesai = sub.add_parser("selesai", help="Tandai tugas selesai.")
    p_selesai.add_argument("id", type=int, help="ID tugas.")
    p_selesai.set_defaults(fungsi=selesai)

    p_hapus = sub.add_parser("hapus", help="Hapus tugas.")
    p_hapus.add_argument("id", type=int, help="ID tugas.")
    p_hapus.add_argument("--ya", action="store_true",
                         help="Hapus tanpa konfirmasi.")
    p_hapus.set_defaults(fungsi=hapus)

    p_stat = sub.add_parser("statistik", help="Tampilkan ringkasan tugas.")
    p_stat.set_defaults(fungsi=statistik)

    return parser


def main(argv=None):
    args = buat_parser().parse_args(argv)
    args.fungsi(args)


if __name__ == "__main__":
    main()
