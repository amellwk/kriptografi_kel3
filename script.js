const $ = id => document.getElementById(id);

const esc = s => String(s).replace(/[&<>"']/g, c => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#39;'
}[c]));

const vis = s => esc(s).replace(/ /g, '<span class="sp">␣</span>');

const DEFAULT_PLAIN = $('plain').value;

function hasil(label, teks, id) {
    return `
        <div class="result">
            <div>
                <div class="lbl">${label}</div>
                <div class="val" id="${id}">${vis(teks)}</div>
            </div>
            <button class="ghost small" data-copy="${esc(teks)}">Salin</button>
        </div>`;
}

function renderT1(d) {
    const kata = d.kata.map(k => `
        <div class="word">
            <div class="t"><b>${esc(k.kata)}</b> → ${esc(k.hasil)}</div>
            <div class="chips">
                ${k.langkah.map(l => `
                    <div class="chip">
                        <span class="p">${esc(l.ch)}</span>
                        <span class="n">${l.m === null ? '-' : l.m}</span>
                        <span class="n">${l.c === null ? '-' : l.c}</span>
                        <span class="h">${esc(l.hasil)}</span>
                    </div>`).join('')}
            </div>
        </div>`).join('');

    return `
        <p class="note">Tiap kotak: huruf, M, C = (M + ${d.geser}) mod 26, huruf hasil.</p>
        <div class="words">${kata}</div>`
        + hasil('CIPHERTEXT TEKNIK 1', d.cipher, 'c1');
}

function renderT2(d) {
    const head = Array.from({ length: d.kolom }, (_, j) => `<th>Lajur ${j + 1}</th>`).join('');

    const rows = d.grid.map((r, i) => `
        <tr>
            <th>B${i + 1}</th>
            ${r.map((c, j) => `<td class="${j % 2 ? 'b' : 'a'}">${esc(c)}</td>`).join('')}
        </tr>`).join('');

    const pengisi = d.pengisi ? `, ditambah ${d.pengisi} karakter pengisi _` : '';
    const lajur = d.lajur.map((l, j) => `Lajur ${j + 1}: ${esc(l)}`).join(' | ');

    return `
        <p class="note">
            Spasi ditulis <b>_</b>${pengisi}.
            Total ${d.teks_isi.length} karakter = ${d.baris} baris × ${d.kolom} kolom.
            Teks ditulis <b>vertikal ke bawah</b> per lajur, lalu dibaca <b>horizontal</b> per baris.
        </p>
        <p class="note mono">${lajur}</p>
        <div class="scroll">
            <table class="grid">
                <tr><th></th>${head}</tr>
                ${rows}
            </table>
        </div>`
        + hasil('CIPHERTEXT TEKNIK 2', d.cipher, 'c2');
}

function renderT3(d) {
    const rows = d.blok.map(b => `
        <tr>
            <td>${b.no}</td>
            <td class="m">${vis(b.isi)}</td>
            <td class="m">${b.rumus.map(r => `ke-${r.ke}='${r.ch === ' ' ? '␣' : esc(r.ch)}'`).join(', ')}</td>
            <td class="m"><b>${vis(b.hasil)}</b></td>
        </tr>`).join('');

    const pengisi = d.pengisi_jumlah
        ? `, ditambah ${d.pengisi_jumlah} karakter pengisi (${d.pengisi === ' ' ? 'spasi' : '_'})`
        : '';

    return `
        <p class="note">${d.blok.length} blok × ${d.n} karakter${pengisi}. ␣ = spasi.</p>
        <div class="scroll">
            <table>
                <tr>
                    <th>Blok</th>
                    <th>Isi</th>
                    <th>Diambil (aturan ${d.aturan.join(' ')})</th>
                    <th>Hasil</th>
                </tr>
                ${rows}
            </table>
        </div>`
        + hasil('CIPHERTEXT TEKNIK 3', d.cipher, 'c3');
}

function renderT4(d) {
    const rows = d.baris.map(b => `
        <tr>
            <td class="m">${esc(b.kata)}</td>
            <td class="m">${esc(b.awal)}</td>
            <td>${esc(b.jenis)}</td>
            <td class="m">+ ${esc(b.akhiran)}</td>
            <td class="m"><b>${esc(b.hasil)}</b></td>
        </tr>`).join('');

    return `
        <div class="scroll">
            <table>
                <tr>
                    <th>Plaintext</th>
                    <th>Huruf awal</th>
                    <th>Jenis</th>
                    <th>Aturan</th>
                    <th>Ciphertext</th>
                </tr>
                ${rows}
            </table>
        </div>`
        + hasil('CIPHERTEXT TEKNIK 4', d.cipher, 'c4');
}

function renderT5(d) {
    const dihapus = new Set(d.posisi.map(p => p.pos));

    const strip = Array.from(d.teks_underscore).map((ch, i) => `
        <div class="cell ${dihapus.has(i + 1) ? 'del' : ''}">
            <b>${esc(ch)}</b>
            <small>${i + 1}</small>
        </div>`).join('');

    return `
        <p class="note">
            Spasi ditulis <b>_</b> dan ikut dihitung (${d.panjang} karakter).
            Merah = karakter ke-${d.ke}, ke-${d.ke * 2}, ... yang dihapus.
        </p>
        <div class="strip">${strip}</div>
        <p class="note" style="margin-top: 14px">
            Badan (sisa): <span class="mono">${esc(d.sisa)}</span><br>
            Lampiran (dihapus): <span class="mono">${esc(d.lampiran) || '(kosong)'}</span>
        </p>`
        + hasil('CIPHERTEXT TEKNIK 5', d.cipher, 'c5');
}

function kartu(no, judul, aturan, isi) {
    return `
        <section class="card" id="t${no}" aria-labelledby="jt${no}">
            <div class="card-head th${no}">
                <span class="num" aria-hidden="true">${no}</span>
                <div>
                    <span class="eyebrow">Teknik ${no}</span>
                    <h2 id="jt${no}">${judul}</h2>
                    <p class="rule">${aturan}</p>
                </div>
            </div>
            <div class="body">${isi}</div>
        </section>`;
}

function render(r) {
    const aturanT3 = r.t3.aturan.join(' ');

    $('out').innerHTML =
        kartu(
            1,
            'Substitusi (Caesar Cipher)',
            `C = (M + ${r.t1.geser}) mod 26`,
            renderT1(r.t1)
        ) +
        kartu(
            2,
            'Blocking',
            `Tulis vertikal per lajur, baca horizontal per baris. Kunci: ${r.t2.kolom} kolom`,
            renderT2(r.t2)
        ) +
        kartu(
            3,
            'Permutasi',
            `Blok ${r.t3.n} karakter, aturan ${aturanT3}`,
            renderT3(r.t3)
        ) +
        kartu(
            4,
            'Ekspansi',
            `Awal konsonan / angka ganjil: + ${esc(r.t4.akhiran_konsonan)}. Awal vokal / angka genap: + ${esc(r.t4.akhiran_vokal)}`,
            renderT4(r.t4)
        ) +
        kartu(
            5,
            'Pemampatan',
            `Hapus setiap karakter ke-${r.t5.ke}, lampiran setelah tanda #`,
            renderT5(r.t5)
        );
}

async function jalankan() {
    const err = $('err');
    err.style.display = 'none';

    try {
        const res = await fetch('/api/enkripsi', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                plaintext: $('plain').value,
                geser: $('geser').value,
                kolom: $('kolom').value,
                aturan: $('aturan').value,
                ke: $('ke').value,
                underscore: $('us').checked,
                ekspansi_vokal: $('ekv').value,
                ekspansi_konsonan: $('ekk').value
            })
        });

        const data = await res.json();

        if (!res.ok) {
            throw new Error(data.error || 'Terjadi kesalahan.');
        }

        render(data);
    } catch (e) {
        err.textContent = e.message;
        err.style.display = 'block';
    }
}

document.addEventListener('click', e => {
    const b = e.target.closest('[data-copy]');

    if (b) {
        navigator.clipboard.writeText(b.dataset.copy);

        const teksAsli = b.textContent;
        b.textContent = 'Tersalin';

        setTimeout(() => {
            b.textContent = teksAsli;
        }, 1200);
    }
});

$('go').onclick = jalankan;

$('reset').onclick = () => {
    $('plain').value = DEFAULT_PLAIN;
    $('geser').value = 5;
    $('kolom').value = 5;
    $('aturan').value = '4 1 3 2';
    $('ke').value = 5;
    $('us').checked = false;
    $('ekv').value = 'ELF';
    $('ekk').value = 'XR';
    jalankan();
};

let timer;

['plain', 'geser', 'kolom', 'aturan', 'ke', 'us', 'ekv', 'ekk'].forEach(id => {
    $(id).addEventListener('input', () => {
        clearTimeout(timer);
        timer = setTimeout(jalankan, 350);
    });
});

jalankan();
