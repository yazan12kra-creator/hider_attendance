import os
import io
import uuid
import base64
from flask import Flask, render_template_string, request, send_from_directory, redirect, url_for
import qrcode

app = Flask(__name__)

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

HTML_PAGE = '''
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>QR File Studio</title>
    <style>
        :root {
            --bg: #f6f7fb;
            --card: #ffffff;
            --text: #111827;
            --muted: #6b7280;
            --accent-bg: #dbeafe;
            --accent-border: #93c5fd;
            --accent-text: #1d4ed8;
            --mode-vivid: 0;
        }

        body.vivid {
            --bg: #0f172a;
            --card: #1e293b;
            --text: #f8fafc;
            --muted: #cbd5e1;
        }

        * { box-sizing: border-box; }

        body {
            margin: 0;
            padding: 24px;
            background: var(--bg);
            color: var(--text);
            font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Segoe UI", Roboto, sans-serif;
            transition: background 0.25s ease, color 0.25s ease;
        }

        .container {
            max-width: 780px;
            margin: 0 auto;
        }

        /* زخرفة إنكليزية كبيرة بخط آيفون واضح */
        .hero-ornament {
            text-align: center;
            padding: 22px 16px;
            margin-bottom: 20px;
            border-radius: 28px;
            background: var(--card);
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.07);
            position: relative;
            overflow: hidden;
        }

        .hero-ornament::before,
        .hero-ornament::after {
            content: "✦";
            position: absolute;
            top: 14px;
            font-size: 22px;
            opacity: 0.45;
        }
        .hero-ornament::before { left: 20px; }
        .hero-ornament::after { right: 20px; }

        .english-display {
            direction: ltr;
            font-size: clamp(2.3rem, 7vw, 4.4rem);
            font-weight: 800;
            letter-spacing: -0.03em;
            line-height: 1.05;
            margin: 0;
            background: linear-gradient(90deg, #6366f1, #ec4899, #06b6d4);
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
        }

        .sub-ornament {
            direction: ltr;
            margin-top: 8px;
            font-size: 0.95rem;
            letter-spacing: 0.22em;
            text-transform: uppercase;
            color: var(--muted);
            font-weight: 600;
        }

        /* شريط الأيقونات التفاعلية */
        .toolbar {
            display: flex;
            flex-wrap: wrap;
            gap: 12px;
            justify-content: center;
            margin-bottom: 22px;
        }

        .icon-btn {
            display: inline-flex;
            align-items: center;
            gap: 10px;
            padding: 13px 18px;
            border-radius: 20px;
            border: 2px solid transparent;
            background: var(--card);
            color: var(--text);
            font-size: 15px;
            font-weight: 600;
            cursor: pointer;
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.06);
            transition: transform 0.16s ease, background 0.22s ease, border-color 0.22s ease, color 0.22s ease;
        }

        .icon-btn:active {
            transform: scale(0.95);
        }

        .icon-btn .ico {
            font-size: 20px;
        }

        .icon-btn.active {
            background: var(--tint-bg);
            border-color: var(--tint-border);
            color: var(--tint-text);
        }

        .panel {
            background: var(--card);
            border-radius: 24px;
            padding: 24px;
            box-shadow: 0 10px 28px rgba(0, 0, 0, 0.07);
        }

        .upload-box {
            display: flex;
            flex-direction: column;
            gap: 14px;
            align-items: center;
            text-align: center;
        }

        input[type="file"] {
            width: 100%;
            max-width: 440px;
            padding: 12px;
            border-radius: 16px;
            border: 1.5px dashed #94a3b8;
            background: transparent;
            color: var(--text);
        }

        .submit-btn {
            padding: 13px 26px;
            border: none;
            border-radius: 16px;
            font-size: 16px;
            font-weight: 700;
            color: #fff;
            background: #2563eb;
            cursor: pointer;
        }

        .qr-result {
            margin-top: 24px;
            padding-top: 22px;
            border-top: 1px solid rgba(148, 163, 184, 0.25);
            text-align: center;
        }

        .qr-result img {
            width: 240px;
            height: 240px;
            border-radius: 18px;
            background: #fff;
            padding: 10px;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
        }

        .file-link {
            display: inline-block;
            margin-top: 12px;
            padding: 10px 16px;
            border-radius: 12px;
            background: rgba(37, 99, 235, 0.12);
            color: #2563eb;
            text-decoration: none;
            font-weight: 600;
            word-break: break-all;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="hero-ornament">
            <h1 class="english-display">✦ QR Atelier ✦</h1>
            <div class="sub-ornament">Instant File to Code</div>
        </div>

        <div class="toolbar">
            <button type="button" class="icon-btn" data-pastel-bg="#fce7f3" data-pastel-bd="#f9a8d4" data-pastel-tx="#9d174d"
                    data-vivid-bg="#db2777" data-vivid-bd="#fbcfe8" data-vivid-tx="#ffffff">
                <span class="ico">🎨</span><span>وردي</span>
            </button>
            <button type="button" class="icon-btn" data-pastel-bg="#dbeafe" data-pastel-bd="#93c5fd" data-pastel-tx="#1e40af"
                    data-vivid-bg="#2563eb" data-vivid-bd="#bfdbfe" data-vivid-tx="#ffffff">
                <span class="ico">💎</span><span>أزرق</span>
            </button>
            <button type="button" class="icon-btn" data-pastel-bg="#dcfce7" data-pastel-bd="#86efac" data-pastel-tx="#166534"
                    data-vivid-bg="#059669" data-vivid-bd="#a7f3d0" data-vivid-tx="#ffffff">
                <span class="ico">🌿</span><span>أخضر</span>
            </button>
            <button type="button" class="icon-btn" data-pastel-bg="#fef3c7" data-pastel-bd="#fcd34d" data-pastel-tx="#92400e"
                    data-vivid-bg="#d97706" data-vivid-bd="#fde68a" data-vivid-tx="#ffffff">
                <span class="ico">✨</span><span>ذهبي</span>
            </button>
            <button type="button" class="icon-btn" id="modeToggle" data-pastel-bg="#ede9fe" data-pastel-bd="#c4b5fd" data-pastel-tx="#5b21b6"
                    data-vivid-bg="#7c3aed" data-vivid-bd="#ddd6fe" data-vivid-tx="#ffffff">
                <span class="ico">🌗</span><span id="modeLabel">باهت / حي</span>
            </button>
        </div>

        <div class="panel">
            <form class="upload-box" method="POST" enctype="multipart/form-data">
                <input type="file" name="file" required>
                <button class="submit-btn" type="submit">رفع الملف وتوليد QR Code</button>
            </form>

            {% if qr_b64 %}
            <div class="qr-result">
                <h3>امسح الباركود لفتح الملف: {{ filename }}</h3>
                <img src="data:image/png;base64,{{ qr_b64 }}" alt="QR Code">
                <div>
                    <a class="file-link" href="{{ file_url }}" target="_blank">{{ file_url }}</a>
                </div>
            </div>
            {% endif %}
        </div>
    </div>

    <script>
        let isVivid = false;
        const buttons = document.querySelectorAll('.icon-btn');
        const modeToggle = document.getElementById('modeToggle');
        const modeLabel = document.getElementById('modeLabel');

        function applyButtonPalette(btn) {
            const bg = isVivid ? btn.dataset.vividBg : btn.dataset.pastelBg;
            const bd = isVivid ? btn.dataset.vividBd : btn.dataset.pastelBd;
            const tx = isVivid ? btn.dataset.vividTx : btn.dataset.pastelTx;
            btn.style.setProperty('--tint-bg', bg);
            btn.style.setProperty('--tint-border', bd);
            btn.style.setProperty('--tint-text', tx);
        }

        buttons.forEach(btn => {
            applyButtonPalette(btn);
            btn.addEventListener('click', () => {
                if (btn.id === 'modeToggle') {
                    isVivid = !isVivid;
                    document.body.classList.toggle('vivid', isVivid);
                    modeLabel.textContent = isVivid ? 'لون حي' : 'لون باهت';
                    buttons.forEach(applyButtonPalette);
                } else {
                    buttons.forEach(b => b.classList.remove('active'));
                    btn.classList.add('active');
                    applyButtonPalette(btn);
                }
            });
        });
    </script>
</body>
</html>
'''

@app.route("/", methods=["GET", "POST"])
def index():
    qr_b64 = None
    file_url = None
    filename = None

    if request.method == "POST":
        uploaded = request.files.get("file")
        if uploaded and uploaded.filename:
            safe_name = os.path.basename(uploaded.filename)
            stored_name = f"{uuid.uuid4().hex[:10]}_{safe_name}"
            save_path = os.path.join(app.config["UPLOAD_FOLDER"], stored_name)
            uploaded.save(save_path)

            filename = safe_name
            base_url = request.host_url.rstrip("/")
            file_url = f"{base_url}/files/{stored_name}"

            img = qrcode.make(file_url)
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            qr_b64 = base64.b64encode(buf.getvalue()).decode("utf-8")

    return render_template_string(HTML_PAGE, qr_b64=qr_b64, file_url=file_url, filename=filename)

@app.route("/files/<path:stored_name>")
def serve_file(stored_name):
    return send_from_directory(app.config["UPLOAD_FOLDER"], stored_name, as_attachment=False)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
