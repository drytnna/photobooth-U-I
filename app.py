from flask import Flask, render_template_string, send_file
import os

app = Flask(__name__)

FOLDER = os.path.dirname(os.path.abspath(__file__))

HTML = """
<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">

<title>Photobooth Umam & Ima</title>

<style>
body {
    background: #f8eee9;
    font-family: Arial;
    color: #701522;
    text-align: center;
    margin: 0;
    padding: 20px;
}

h1 {
    font-family: Georgia;
}

.container {
    max-width: 950px;
    margin: auto;
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 25px;
}

.panel {
    background: white;
    padding: 20px;
    border-radius: 15px;
    width: 280px;
    text-align: left;
}

input {
    width: 100%;
    margin: 12px 0;
}

button {
    background: #701522;
    color: white;
    border: none;
    padding: 12px;
    border-radius: 8px;
    cursor: pointer;
    margin: 4px;
}

button.active {
    background: #c27b80;
}

.preview {
    width: min(100%, 420px);
}

canvas {
    width: 100%;
    height: auto;
    background: white;
    border-radius: 10px;
}

.download {
    width: 100%;
    margin-top: 15px;
}

@media(max-width: 600px) {
    .panel {
        width: 100%;
    }
}
</style>
</head>

<body>

<h1>Umam & Ima</h1>
<p>Wedding Photobooth | 10-01-2027</p>

<div class="container">

<div class="panel">

    <h3>Masukkan Foto Anda</h3>

    <label>Foto Pertama (Atas)</label>
    <input type="file" id="foto1" accept="image/*">

    <label>Foto Kedua (Bawah)</label>
    <input type="file" id="foto2" accept="image/*">

    <h3>Pilih Filter</h3>

    <button class="active" onclick="pilihFilter('none',this)">Original</button>
    <button onclick="pilihFilter('warm',this)">Warm</button>
    <button onclick="pilihFilter('vintage',this)">Vintage</button>
    <button onclick="pilihFilter('bw',this)">B&W</button>
    <button onclick="pilihFilter('soft',this)">Soft</button>

    <button class="download" onclick="downloadFoto()">
        Download Foto
    </button>

    <button class="download" onclick="resetFoto()">
        Reset
    </button>

    <p id="status">Silakan masukkan foto.</p>

</div>

<div class="preview">
    <canvas id="hasil" width="1024" height="1536"></canvas>
</div>

</div>

<script>

const canvas = document.getElementById("hasil");
const ctx = canvas.getContext("2d");

const frame = new Image();
frame.src = "/frame";

let foto = [null, null];
let filterAktif = "none";

const posisi = [
    {x:44, y:62, w:934, h:516},
    {x:44, y:618, w:934, h:513}
];

const filters = {
    none: "none",
    warm: "sepia(0.2) saturate(1.2)",
    vintage: "sepia(0.5)",
    bw: "grayscale(1)",
    soft: "brightness(1.1) saturate(0.8)"
};

function gambarFoto(img, area) {

    let skala = Math.max(
        area.w / img.width,
        area.h / img.height
    );

    let lebar = area.w / skala;
    let tinggi = area.h / skala;

    let sx = (img.width - lebar) / 2;
    let sy = (img.height - tinggi) / 2;

    ctx.save();

    ctx.beginPath();
    ctx.rect(area.x, area.y, area.w, area.h);
    ctx.clip();

    ctx.filter = filters[filterAktif];

    ctx.drawImage(
        img,
        sx, sy, lebar, tinggi,
        area.x, area.y, area.w, area.h
    );

    ctx.restore();
}

function tampilkanHasil() {

    ctx.clearRect(0, 0, 1024, 1536);

    posisi.forEach((area, index) => {
        if (foto[index]) {
            gambarFoto(foto[index], area);
        }
    });

    if (frame.complete && frame.naturalWidth > 0) {
        ctx.drawImage(frame, 0, 0, 1024, 1536);
    }
}

frame.onload = tampilkanHasil;

function uploadFoto(input, index) {

    const file = input.files[0];

    if (!file) return;

    if (!file.type.startsWith("image/")) {
        alert("Pilih file gambar!");
        return;
    }

    const url = URL.createObjectURL(file);
    const img = new Image();

    img.onload = function() {

        foto[index] = img;

        tampilkanHasil();

        URL.revokeObjectURL(url);

        document.getElementById("status").innerText =
            "Foto berhasil dimasukkan!";
    };

    img.src = url;
}

document.getElementById("foto1").onchange = function() {
    uploadFoto(this, 0);
};

document.getElementById("foto2").onchange = function() {
    uploadFoto(this, 1);
};

function pilihFilter(nama, tombol) {

    filterAktif = nama;

    document.querySelectorAll(".panel button")
    .forEach(btn => btn.classList.remove("active"));

    tombol.classList.add("active");

    tampilkanHasil();
}

function downloadFoto() {

    if (!foto[0] && !foto[1]) {
        alert("Masukkan foto terlebih dahulu!");
        return;
    }

    const link = document.createElement("a");

    link.download = "Wedding-Umam-Ima.png";

    link.href = canvas.toDataURL("image/png");

    link.click();
}

function resetFoto() {

    foto = [null, null];

    document.getElementById("foto1").value = "";
    document.getElementById("foto2").value = "";

    filterAktif = "none";

    document.querySelectorAll(".panel button")
    .forEach(btn => btn.classList.remove("active"));

    document.querySelector(".panel button").classList.add("active");

    document.getElementById("status").innerText =
        "Foto berhasil direset.";

    tampilkanHasil();
}

</script>

</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)


@app.route("/frame")
def frame_image():
    return send_file(
        os.path.join(FOLDER, "frame_overlay.png"),
        mimetype="image/png"
    )

if __name__ == "__main__":
    app.run(debug=True, port=5000)