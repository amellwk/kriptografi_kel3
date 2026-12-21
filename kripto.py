"""
Tugas Kriptografi - Web Interaktif (5 Teknik Enkripsi)
=======================================================
Jalankan  : python kripto.py
Buka      : http://127.0.0.1:5000   (browser terbuka otomatis)
Berhenti  : tekan Ctrl+C di terminal

Tidak butuh pip install apa pun (hanya library bawaan Python 3.8+).

File yang harus berada di folder yang sama:
    kripto.py, index.html, style.css, script.js

Setiap teknik berdiri sendiri dan selalu memakai PLAINTEXT asli.

Teknik 1 : Substitusi -> Caesar Cipher, C = (M + 5) mod 26
Teknik 2 : Blocking   -> transposisi kolom (sesuai slide): tulis vertikal per
                         lajur, baca horizontal per baris. Kunci = jumlah kolom
Teknik 3 : Permutasi  -> blok 4 karakter, aturan 4 1 3 2
Teknik 4 : Ekspansi   -> kata diawali konsonan / angka ganjil : + XR
                         kata diawali vokal / angka genap     : + ELF
                         (kedua akhiran bisa diubah langsung di web)
Teknik 5 : Pemampatan -> hapus setiap karakter ke-5 (spasi ditulis _), karakter
                         yang dihapus dikumpulkan sebagai lampiran setelah #
"""

import json
import os
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# ------------------------------------------------------------------
# DEFAULT
# ------------------------------------------------------------------
PLAINTEXT = ("UJIAN SISTEM KEAMANAN TEKNOLOGI INFORMASI "
             "DILAKSANAKAN PADA HARI RABU")
VOKAL = "AEIOU"
GESER = 5
ATURAN = [4, 1, 3, 2]   # hasil ke-1 diambil dari karakter ke-4, dst.
KOLOM = 5               # blocking: jumlah kolom (kunci)
KE = 5                  # pemampatan: hapus setiap karakter ke-5
AKHIRAN_KONSONAN = "XR"   # ekspansi: awal konsonan / angka ganjil (bisa diubah di web)
AKHIRAN_VOKAL = "ELF"     # ekspansi: awal vokal / angka genap (bisa diubah di web)
HOST, PORT = "127.0.0.1", 5000

# Folder tempat file web (index.html, style.css, script.js) berada
FOLDER = os.path.dirname(os.path.abspath(__file__))

# Daftar file statis yang boleh diakses: path -> (nama file, content-type)
STATIS = {
    "/style.css": ("style.css", "text/css; charset=utf-8"),
    "/script.js": ("script.js", "application/javascript; charset=utf-8"),
}


# ------------------------------------------------------------------
# TEKNIK 1: SUBSTITUSI (CAESAR CIPHER)
# ------------------------------------------------------------------
def caesar_enkripsi(teks, geser=GESER):
    daftar_kata = []
    for kata in teks.split(" "):
        langkah, hasil = [], ""
        for ch in kata:
            if "A" <= ch <= "Z":
                m = ord(ch) - ord("A")
                c = (m + geser) % 26
                huruf = chr(c + ord("A"))
                langkah.append({"ch": ch, "m": m, "c": c, "hasil": huruf})
            else:  # angka / tanda baca tidak diubah
                huruf = ch
                langkah.append({"ch": ch, "m": None, "c": None, "hasil": ch})
            hasil += huruf
        daftar_kata.append({"kata": kata, "hasil": hasil, "langkah": langkah})
    cipher = " ".join(k["hasil"] for k in daftar_kata)
    return {"geser": geser, "kata": daftar_kata, "cipher": cipher}


# ------------------------------------------------------------------
# TEKNIK 2: BLOCKING (transposisi kolom, sesuai slide)
# ------------------------------------------------------------------
def blocking_enkripsi(teks, kolom=KOLOM):
    t = teks.replace(" ", "_")                  # spasi ditulis _
    pengisi = (-len(t)) % kolom
    t_isi = t + "_" * pengisi
    baris = len(t_isi) // kolom

    # teks ditulis VERTIKAL ke bawah per lajur
    lajur = [t_isi[j * baris:(j + 1) * baris] for j in range(kolom)]
    # grid[i][j] = baris ke-i, kolom ke-j
    grid = [[lajur[j][i] for j in range(kolom)] for i in range(baris)]
    # ciphertext dibaca HORIZONTAL per baris
    cipher = "".join("".join(r) for r in grid)
    return {"kolom": kolom, "baris": baris, "teks_underscore": t,
            "pengisi": pengisi, "teks_isi": t_isi, "lajur": lajur,
            "grid": grid, "cipher": cipher}


# ------------------------------------------------------------------
# TEKNIK 3: PERMUTASI (blok 4 karakter, aturan 4 1 3 2)
# ------------------------------------------------------------------
def permutasi_enkripsi(teks, aturan=None, pakai_underscore=False):
    aturan = aturan or ATURAN
    n = len(aturan)
    pengisi = "_" if pakai_underscore else " "
    if pakai_underscore:
        teks = teks.replace(" ", "_")
    sisa = (-len(teks)) % n
    teks_isi = teks + pengisi * sisa

    blok = []
    for i in range(0, len(teks_isi), n):
        b = teks_isi[i:i + n]
        h = "".join(b[k - 1] for k in aturan)
        blok.append({"no": i // n + 1, "isi": b, "hasil": h,
                     "rumus": [{"ke": k, "ch": b[k - 1]} for k in aturan]})
    cipher = "".join(x["hasil"] for x in blok)
    return {"aturan": aturan, "n": n, "teks": teks, "pengisi_jumlah": sisa,
            "pengisi": pengisi, "teks_isi": teks_isi, "blok": blok,
            "cipher": cipher}


# ------------------------------------------------------------------
# TEKNIK 4: EKSPANSI (per kata)
# ------------------------------------------------------------------
def awalan_vokal_atau_genap(kata):
    awal = kata[0]
    if awal.isdigit():
        genap = int(awal) % 2 == 0
        return genap, "angka genap" if genap else "angka ganjil"
    return awal in VOKAL, "vokal" if awal in VOKAL else "konsonan"


def ekspansi_enkripsi(teks, akhiran_vokal=AKHIRAN_VOKAL,
                      akhiran_konsonan=AKHIRAN_KONSONAN):
    baris, hasil_kata = [], []
    for kata in teks.split(" "):
        elf, jenis = awalan_vokal_atau_genap(kata)
        akhiran = akhiran_vokal if elf else akhiran_konsonan
        hasil = kata + akhiran
        baris.append({"kata": kata, "awal": kata[0], "jenis": jenis,
                      "akhiran": akhiran, "hasil": hasil})
        hasil_kata.append(hasil)
    return {"baris": baris, "cipher": " ".join(hasil_kata),
            "akhiran_vokal": akhiran_vokal,
            "akhiran_konsonan": akhiran_konsonan}


# ------------------------------------------------------------------
# TEKNIK 5: PEMAMPATAN
# ------------------------------------------------------------------
def pemampatan_enkripsi(teks, ke=KE):
    t = teks.replace(" ", "_")                  # spasi ditulis _ & ikut dihitung
    posisi = list(range(ke, len(t) + 1, ke))
    dihapus = "".join(t[p - 1] for p in posisi)
    sisa = "".join(ch for i, ch in enumerate(t, 1) if i % ke != 0)
    return {"ke": ke, "teks_underscore": t, "panjang": len(t),
            "posisi": [{"pos": p, "ch": t[p - 1]} for p in posisi],
            "sisa": sisa, "lampiran": dihapus, "cipher": f"{sisa}#{dihapus}"}


# ------------------------------------------------------------------
# GABUNGAN: jalankan semua teknik dari PLAINTEXT asli
# ------------------------------------------------------------------
def proses_semua(data):
    teks = " ".join(str(data.get("plaintext", "")).upper().split())
    if not teks:
        raise ValueError("Plaintext tidak boleh kosong.")
    if len(teks) > 500:
        raise ValueError("Plaintext maksimal 500 karakter.")

    try:
        geser = int(data.get("geser", GESER))
        kolom = int(data.get("kolom", KOLOM))
        ke = int(data.get("ke", KE))
        aturan = [int(x) for x in str(data.get("aturan", "4 1 3 2"))
                  .replace(",", " ").split()]
    except ValueError:
        raise ValueError("Semua kunci harus berupa angka.")

    if not 1 <= geser <= 25:
        raise ValueError("Geser Caesar harus antara 1 dan 25.")
    if not 2 <= kolom <= 20:
        raise ValueError("Jumlah kolom blocking harus antara 2 dan 20.")
    if not 2 <= ke <= 20:
        raise ValueError("Pemampatan: 'setiap karakter ke-' harus 2 sampai 20.")
    if len(aturan) < 2 or sorted(aturan) != list(range(1, len(aturan) + 1)):
        raise ValueError("Aturan permutasi harus permutasi 1..n, "
                         "contoh: 4 1 3 2")

    akhiran_vokal = str(data.get("ekspansi_vokal", AKHIRAN_VOKAL)).strip().upper()
    akhiran_konsonan = str(data.get("ekspansi_konsonan",
                                    AKHIRAN_KONSONAN)).strip().upper()
    for akhiran in (akhiran_vokal, akhiran_konsonan):
        if not 1 <= len(akhiran) <= 10 or " " in akhiran:
            raise ValueError("Akhiran ekspansi harus 1 sampai 10 karakter "
                             "tanpa spasi.")

    return {
        "plaintext": teks,
        "t1": caesar_enkripsi(teks, geser),
        "t2": blocking_enkripsi(teks, kolom),
        "t3": permutasi_enkripsi(teks, aturan,
                                 bool(data.get("underscore", False))),
        "t4": ekspansi_enkripsi(teks, akhiran_vokal, akhiran_konsonan),
        "t5": pemampatan_enkripsi(teks, ke),
    }


# ------------------------------------------------------------------
# SERVER
# ------------------------------------------------------------------
def baca_file(nama):
    with open(os.path.join(FOLDER, nama), "rb") as f:
        return f.read()


class Handler(BaseHTTPRequestHandler):
    def _kirim(self, kode, tipe, isi):
        self.send_response(kode)
        self.send_header("Content-Type", tipe)
        self.send_header("Content-Length", str(len(isi)))
        self.end_headers()
        self.wfile.write(isi)

    def do_GET(self):
        try:
            if self.path in ("/", "/index.html"):
                halaman = baca_file("index.html").decode("utf-8")
                halaman = halaman.replace("__PLAINTEXT__", PLAINTEXT)
                self._kirim(200, "text/html; charset=utf-8",
                            halaman.encode("utf-8"))
            elif self.path in STATIS:
                nama, tipe = STATIS[self.path]
                self._kirim(200, tipe, baca_file(nama))
            else:
                self._kirim(404, "text/plain; charset=utf-8", b"Tidak ditemukan")
        except FileNotFoundError:
            self._kirim(500, "text/plain; charset=utf-8",
                        b"File index.html / style.css / script.js tidak ditemukan "
                        b"di folder yang sama dengan kripto.py")

    def do_POST(self):
        if self.path != "/api/enkripsi":
            return self._kirim(404, "text/plain; charset=utf-8", b"Tidak ditemukan")
        try:
            panjang = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(panjang) or b"{}")
            hasil, kode = proses_semua(data), 200
        except (ValueError, json.JSONDecodeError) as e:
            hasil, kode = {"error": str(e)}, 400
        self._kirim(kode, "application/json; charset=utf-8",
                    json.dumps(hasil, ensure_ascii=False).encode("utf-8"))

    def log_message(self, *args):  # terminal tetap bersih
        pass


def main():
    server = None
    for port in range(PORT, PORT + 20):
        try:
            server = ThreadingHTTPServer((HOST, port), Handler)
            break
        except OSError:
            continue
    if server is None:
        raise SystemExit("Tidak ada port kosong. Tutup aplikasi lain lalu coba lagi.")
    url = f"http://{HOST}:{server.server_address[1]}"
    print(f"Aplikasi berjalan di {url}   (Ctrl+C untuk berhenti)")
    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer dihentikan.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
