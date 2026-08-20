# 🌐 Language Translation Tool (Python)

A feature-packed, intelligent Language Translation application built in **Python**. It supports over 50 languages, automatic language detection, multi-engine translation (Google Translate, MyMemory API, offline dictionary fallbacks), Text-to-Speech (TTS), clipboard actions, quick language tags, and translation history.

---

## 🚀 Key Features

1. **User Interface Options**:
   - **Desktop GUI (Tkinter)**: Modern dark theme with dual text panels, character counters, swap languages, copy button, and voice synthesis.
   - **Web Server (HTML5/CSS3)**: Glassmorphic browser UI accessible on `http://localhost:8000`.
   - **CLI (Command Line Interface)**: Interactive terminal translation tool.

2. **Translation Engine**:
   - Multi-engine resilience using `deep_translator`, Google Translate Web API, MyMemory API, and built-in offline dictionary fallback.
   - Automatic source language detection.
   - 50+ world languages supported (English, Spanish, French, German, Hindi, Telugu, Tamil, Japanese, Chinese, Russian, Arabic, etc.).

3. **Usability Enhancements**:
   - **Text-to-Speech (TTS)**: Listen to original text and translated audio.
   - **Copy to Clipboard**: One-click copying with visual confirmation.
   - **Keyboard Shortcuts**: `Ctrl + Enter` (or `Cmd + Enter`) to translate instantly.
   - **Translation History**: Store and reload past translations.

---

## 💻 How to Run

### 1. Run Desktop GUI (Tkinter)
```bash
python3 main.py --mode gui
# or directly:
python3 gui_app.py
```

### 2. Run Web Application (Browser Interface)
```bash
python3 main.py --mode web
# or directly:
python3 web_app.py
```
Then open `http://localhost:8000` in any browser!

### 3. Run Command Line Interface (CLI)
```bash
python3 main.py --mode cli
# or directly:
python3 cli_app.py
```

---

## 📂 Project Architecture

```
language_translator/
├── translator_engine.py   # Translation logic, APIs & TTS module
├── gui_app.py             # Desktop Tkinter GUI application
├── web_app.py             # Web Server & HTML5/CSS3 Glassmorphic UI
├── cli_app.py             # Interactive Command-Line interface
├── main.py                # Universal launcher
└── README.md              # Project documentation
```
## Developer
- **Karamthot Kalpana Sree**
