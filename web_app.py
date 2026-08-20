"""
Language Translation Tool - Web Server Application (Python)
Serves a responsive, modern HTML5 glassmorphic web UI with REST API integration for translation & TTS.
"""

import sys
import os
import json
import urllib.parse
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading

# Import core translation engine
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from translator_engine import LANGUAGES, translate_text, speak_text

PORT = 8000

HTML_CONTENT = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>GlobalTranslate AI - Language Translation Tool</title>
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-color: #0f172a;
            --card-bg: rgba(30, 41, 59, 0.7);
            --card-border: rgba(255, 255, 255, 0.1);
            --accent-color: #6366f1;
            --accent-hover: #4f46e5;
            --text-primary: #f8fafc;
            --text-secondary: #94a3b8;
            --success-color: #10b981;
            --radius: 16px;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Outfit', 'Inter', sans-serif;
        }

        body {
            background-color: var(--bg-color);
            background-image: 
                radial-gradient(at 0% 0%, rgba(99, 102, 241, 0.15) 0px, transparent 50%),
                radial-gradient(at 100% 100%, rgba(16, 185, 129, 0.1) 0px, transparent 50%);
            color: var(--text-primary);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
            padding: 2rem 1rem;
        }

        .container {
            width: 100%;
            max-width: 1000px;
        }

        header {
            text-align: center;
            margin-bottom: 2rem;
        }

        header h1 {
            font-size: 2.2rem;
            font-weight: 700;
            background: linear-gradient(135deg, #a5b4fc, #6366f1, #34d399);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.5rem;
        }

        header p {
            color: var(--text-secondary);
            font-size: 0.95rem;
        }

        /* Language Control Bar */
        .controls-card {
            background: var(--card-bg);
            backdrop-filter: blur(12px);
            border: 1px solid var(--card-border);
            border-radius: var(--radius);
            padding: 1rem 1.5rem;
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 1rem;
            margin-bottom: 1.5rem;
            box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3);
        }

        .lang-group {
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        label {
            font-weight: 600;
            color: var(--accent-color);
            font-size: 0.9rem;
        }

        select {
            background: #0f172a;
            color: var(--text-primary);
            border: 1px solid var(--card-border);
            padding: 0.6rem 1rem;
            border-radius: 10px;
            font-size: 0.95rem;
            outline: none;
            cursor: pointer;
            transition: all 0.2s;
        }

        select:focus {
            border-color: var(--accent-color);
            box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.3);
        }

        .swap-btn {
            background: var(--accent-color);
            color: white;
            border: none;
            width: 42px;
            height: 42px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.2rem;
            cursor: pointer;
            transition: transform 0.3s ease, background-color 0.2s;
        }

        .swap-btn:hover {
            background-color: var(--accent-hover);
            transform: rotate(180deg);
        }

        .quick-presets {
            display: flex;
            gap: 0.4rem;
        }

        .preset-chip {
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid var(--card-border);
            color: var(--text-secondary);
            padding: 0.3rem 0.6rem;
            border-radius: 8px;
            font-size: 0.8rem;
            cursor: pointer;
            transition: all 0.2s;
        }

        .preset-chip:hover {
            background: var(--accent-color);
            color: white;
        }

        /* Dual Panels Grid */
        .grid-panels {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 1.5rem;
            margin-bottom: 1.5rem;
        }

        @media (max-width: 768px) {
            .grid-panels { grid-template-columns: 1fr; }
        }

        .panel {
            background: var(--card-bg);
            backdrop-filter: blur(12px);
            border: 1px solid var(--card-border);
            border-radius: var(--radius);
            padding: 1.2rem;
            display: flex;
            flex-direction: column;
            box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3);
        }

        .panel-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.8rem;
        }

        .panel-title {
            font-weight: 600;
            font-size: 0.95rem;
            color: var(--text-primary);
        }

        .char-count, .engine-tag {
            font-size: 0.8rem;
            color: var(--text-secondary);
        }

        textarea {
            width: 100%;
            height: 180px;
            background: rgba(15, 23, 42, 0.6);
            border: 1px solid var(--card-border);
            border-radius: 10px;
            padding: 1rem;
            color: var(--text-primary);
            font-size: 1rem;
            resize: vertical;
            outline: none;
            transition: border-color 0.2s;
        }

        textarea:focus {
            border-color: var(--accent-color);
        }

        .panel-actions {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-top: 0.8rem;
        }

        .btn-action {
            background: transparent;
            border: none;
            color: var(--text-secondary);
            font-size: 0.9rem;
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            cursor: pointer;
            padding: 0.4rem 0.8rem;
            border-radius: 8px;
            transition: all 0.2s;
        }

        .btn-action:hover {
            background: rgba(255, 255, 255, 0.1);
            color: var(--text-primary);
        }

        .btn-action.accent {
            color: var(--accent-color);
        }

        .btn-action.accent:hover {
            color: #818cf8;
        }

        .btn-translate {
            width: 100%;
            background: linear-gradient(135deg, var(--accent-color), var(--accent-hover));
            color: white;
            border: none;
            padding: 0.9rem;
            border-radius: var(--radius);
            font-size: 1.05rem;
            font-weight: 600;
            cursor: pointer;
            transition: transform 0.2s, box-shadow 0.2s;
            margin-bottom: 1.5rem;
            box-shadow: 0 4px 15px rgba(99, 102, 241, 0.4);
        }

        .btn-translate:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(99, 102, 241, 0.6);
        }

        .btn-translate:active {
            transform: translateY(0);
        }

        /* History Section */
        .history-card {
            background: var(--card-bg);
            border: 1px solid var(--card-border);
            border-radius: var(--radius);
            padding: 1.2rem;
        }

        .history-header {
            font-weight: 600;
            font-size: 0.95rem;
            color: var(--text-secondary);
            margin-bottom: 0.8rem;
        }

        .history-list {
            list-style: none;
            max-height: 150px;
            overflow-y: auto;
        }

        .history-item {
            background: rgba(15, 23, 42, 0.4);
            border: 1px solid rgba(255, 255, 255, 0.05);
            padding: 0.6rem 0.9rem;
            border-radius: 8px;
            margin-bottom: 0.5rem;
            font-size: 0.85rem;
            display: flex;
            justify-content: space-between;
            cursor: pointer;
        }

        .history-item:hover {
            border-color: var(--accent-color);
        }

        /* Toast notification */
        .toast {
            position: fixed;
            bottom: 20px;
            right: 20px;
            background: var(--success-color);
            color: white;
            padding: 0.8rem 1.2rem;
            border-radius: 10px;
            font-weight: 500;
            box-shadow: 0 10px 20px rgba(0,0,0,0.3);
            opacity: 0;
            transform: translateY(20px);
            transition: all 0.3s ease;
            pointer-events: none;
        }

        .toast.show {
            opacity: 1;
            transform: translateY(0);
        }
    </style>
</head>
<body>

    <div class="container">
        <header>
            <h1>🌐 GlobalTranslate AI</h1>
            <p>Real-Time Language Translation Tool powered by Python</p>
        </header>

        <!-- Controls Bar -->
        <div class="controls-card">
            <div class="lang-group">
                <label for="srcLang">From</label>
                <select id="srcLang">
                    <option value="Auto Detect" selected>Auto Detect</option>
                </select>
            </div>

            <button class="swap-btn" id="swapBtn" title="Swap Languages">⇄</button>

            <div class="lang-group">
                <label for="tgtLang">To</label>
                <select id="tgtLang"></select>
            </div>

            <div class="quick-presets">
                <span class="preset-chip" onclick="setPreset('Spanish')">ES</span>
                <span class="preset-chip" onclick="setPreset('French')">FR</span>
                <span class="preset-chip" onclick="setPreset('German')">DE</span>
                <span class="preset-chip" onclick="setPreset('Hindi')">HI</span>
                <span class="preset-chip" onclick="setPreset('Japanese')">JA</span>
            </div>
        </div>

        <!-- Panels Grid -->
        <div class="grid-panels">
            <!-- Source Panel -->
            <div class="panel">
                <div class="panel-header">
                    <span class="panel-title">Source Text</span>
                    <span class="char-count" id="charCount">0 characters</span>
                </div>
                <textarea id="srcText" placeholder="Enter text to translate here... (Ctrl+Enter to translate)"></textarea>
                <div class="panel-actions">
                    <div>
                        <button class="btn-action" onclick="clearText()">🗑 Clear</button>
                        <button class="btn-action" onclick="pasteText()">📋 Paste</button>
                    </div>
                    <button class="btn-action accent" onclick="speakSource()">🔊 Listen</button>
                </div>
            </div>

            <!-- Target Panel -->
            <div class="panel">
                <div class="panel-header">
                    <span class="panel-title">Translated Text</span>
                    <span class="engine-tag" id="engineTag">Ready</span>
                </div>
                <textarea id="tgtText" readonly placeholder="Translation will appear here..."></textarea>
                <div class="panel-actions">
                    <button class="btn-action accent" onclick="copyTranslation()">📋 Copy Translation</button>
                    <button class="btn-action accent" onclick="speakTarget()">🔊 Listen</button>
                </div>
            </div>
        </div>

        <!-- Translate Action Button -->
        <button class="btn-translate" id="translateBtn" onclick="performTranslation()">⚡ Translate Now</button>

        <!-- Translation History -->
        <div class="history-card">
            <div class="history-header">📜 Recent Translations</div>
            <ul class="history-list" id="historyList">
                <li style="color: var(--text-secondary); font-style: italic; font-size: 0.85rem;">No recent translations yet.</li>
            </ul>
        </div>
    </div>

    <div class="toast" id="toast">Notification</div>

    <script>
        let languages = {};

        // Fetch languages list from server
        async function initLanguages() {
            try {
                const res = await fetch('/api/languages');
                languages = await res.json();

                const srcSelect = document.getElementById('srcLang');
                const tgtSelect = document.getElementById('tgtLang');

                srcSelect.innerHTML = '<option value="Auto Detect">Auto Detect</option>';
                tgtSelect.innerHTML = '';

                for (let lang in languages) {
                    if (lang !== "Auto Detect") {
                        const opt1 = document.createElement('option');
                        opt1.value = lang;
                        opt1.textContent = lang;
                        srcSelect.appendChild(opt1);

                        const opt2 = document.createElement('option');
                        opt2.value = lang;
                        opt2.textContent = lang;
                        if (lang === 'Spanish') opt2.selected = true;
                        tgtSelect.appendChild(opt2);
                    }
                }
            } catch (err) {
                console.error("Language load failed:", err);
            }
        }

        // Live Char Counter
        const srcText = document.getElementById('srcText');
        const charCount = document.getElementById('charCount');
        srcText.addEventListener('input', () => {
            charCount.textContent = `${srcText.value.length} characters`;
        });

        // Ctrl+Enter shortcut
        srcText.addEventListener('keydown', (e) => {
            if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
                e.preventDefault();
                performTranslation();
            }
        });

        // Swap
        document.getElementById('swapBtn').addEventListener('click', () => {
            const srcSel = document.getElementById('srcLang');
            const tgtSel = document.getElementById('tgtLang');

            const tempVal = srcSel.value;
            if (tempVal !== "Auto Detect") {
                srcSel.value = tgtSel.value;
                tgtSel.value = tempVal;
            }

            const tempTxt = srcText.value;
            srcText.value = document.getElementById('tgtText').value;
            document.getElementById('tgtText').value = tempTxt;
            charCount.textContent = `${srcText.value.length} characters`;
        });

        // Perform Translation
        async function performTranslation() {
            const text = srcText.value.trim();
            if (!text) {
                showToast("Please enter text to translate!");
                return;
            }

            const srcLang = document.getElementById('srcLang').value;
            const tgtLang = document.getElementById('tgtLang').value;
            const btn = document.getElementById('translateBtn');
            const engineTag = document.getElementById('engineTag');

            btn.disabled = true;
            btn.textContent = "⏳ Translating...";
            engineTag.textContent = "Fetching...";

            try {
                const res = await fetch('/api/translate', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ text, source: srcLang, target: tgtLang })
                });

                const data = await res.json();
                document.getElementById('tgtText').value = data.translated_text;
                engineTag.textContent = `Engine: ${data.engine}`;

                addToHistory(srcLang, tgtLang, text, data.translated_text);
            } catch (err) {
                showToast("Translation error occurred");
                console.error(err);
            } finally {
                btn.disabled = false;
                btn.textContent = "⚡ Translate Now";
            }
        }

        function setPreset(langName) {
            document.getElementById('tgtLang').value = langName;
            performTranslation();
        }

        function clearText() {
            srcText.value = '';
            document.getElementById('tgtText').value = '';
            charCount.textContent = '0 characters';
        }

        async function pasteText() {
            try {
                const text = await navigator.clipboard.readText();
                srcText.value = text;
                charCount.textContent = `${srcText.value.length} characters`;
            } catch (e) {
                showToast("Clipboard access denied");
            }
        }

        function copyTranslation() {
            const tgtText = document.getElementById('tgtText').value;
            if (tgtText) {
                navigator.clipboard.writeText(tgtText);
                showToast("✓ Copied to clipboard!");
            }
        }

        function speakSource() {
            const text = srcText.value;
            if (text) speakBrowser(text, document.getElementById('srcLang').value);
        }

        function speakTarget() {
            const text = document.getElementById('tgtText').value;
            if (text) speakBrowser(text, document.getElementById('tgtLang').value);
        }

        function speakBrowser(text, langName) {
            if ('speechSynthesis' in window) {
                const utterance = new SpeechSynthesisUtterance(text);
                window.speechSynthesis.speak(utterance);
            } else {
                fetch(`/api/speak?text=${encodeURIComponent(text)}&lang=${encodeURIComponent(langName)}`);
            }
        }

        function addToHistory(src, tgt, input, output) {
            const list = document.getElementById('historyList');
            if (list.children[0] && list.children[0].tagName === 'LI' && list.children[0].textContent.includes('No recent')) {
                list.innerHTML = '';
            }

            const item = document.createElement('li');
            item.className = 'history-item';
            item.innerHTML = `<span><strong>[${src} ➔ ${tgt}]</strong> ${input.substring(0, 30)}...</span> <span>➜ ${output.substring(0, 30)}...</span>`;
            item.onclick = () => {
                srcText.value = input;
                document.getElementById('tgtText').value = output;
                charCount.textContent = `${input.length} characters`;
            };
            list.insertBefore(item, list.firstChild);
        }

        function showToast(msg) {
            const t = document.getElementById('toast');
            t.textContent = msg;
            t.classList.add('show');
            setTimeout(() => t.classList.remove('show'), 2500);
        }

        window.onload = initLanguages;
    </script>
</body>
</html>
"""


class TranslationRequestHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass  # Suppress default server logs for clean terminal output

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/" or parsed.path == "/index.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_CONTENT.encode("utf-8"))

        elif parsed.path == "/api/languages":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(LANGUAGES).encode("utf-8"))

        elif parsed.path == "/api/speak":
            query = urllib.parse.parse_qs(parsed.query)
            text = query.get("text", [""])[0]
            lang = query.get("lang", ["English"])[0]
            speak_text(text, lang)
            self.send_response(200)
            self.end_headers()

        else:
            self.send_error(404, "File Not Found")

    def do_POST(self):
        if self.path == "/api/translate":
            content_length = int(self.headers.get("Content-Length", 0))
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode("utf-8"))

            text = data.get("text", "")
            source = data.get("source", "Auto Detect")
            target = data.get("target", "Spanish")

            result = translate_text(text, source, target)

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(result).encode("utf-8"))


def run_web_server(port=PORT):
    server_address = ("", port)
    httpd = HTTPServer(server_address, TranslationRequestHandler)
    print(f"🚀 Language Translation Web Server running at http://localhost:{port}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server.")
        httpd.server_close()


if __name__ == "__main__":
    run_web_server()
