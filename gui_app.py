"""
Language Translation Tool - Desktop GUI (Tkinter)
Modern UI for interactive text translation with language selection, TTS, copy actions, and history log.
"""

import sys
import os
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter.scrolledtext import ScrolledText

# Import translation engine from local directory
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from translator_engine import LANGUAGES, CODE_TO_LANG, translate_text, speak_text


class TranslationApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Global Translate AI - Language Translation Tool")
        self.geometry("950 DIGITS".replace("DIGITS", "700"))
        self.minsize(850, 600)
        self.configure(bg="#0f172a")  # Slate 900 background

        # Colors & Styling Palette
        self.colors = {
            "bg": "#0f172a",
            "card_bg": "#1e293b",
            "input_bg": "#0f172a",
            "accent": "#6366f1",        # Indigo accent
            "accent_hover": "#4f46e5",
            "text": "#f8fafc",
            "text_secondary": "#94a3b8",
            "border": "#334155",
            "success": "#10b981",
            "warning": "#f59e0b",
            "button_bg": "#334155",
            "button_fg": "#ffffff"
        }

        self.history_records = []
        self._init_styles()
        self._create_widgets()
        self.bind("<Control-Return>", lambda e: self.on_translate())

    def _init_styles(self):
        """Configure TTK widget styles."""
        self.style = ttk.Style(self)
        self.style.theme_use("clam")

        # Configure Combobox style
        self.style.configure("TCombobox",
                             fieldbackground=self.colors["card_bg"],
                             background=self.colors["accent"],
                             foreground=self.colors["text"],
                             darkcolor=self.colors["border"],
                             lightcolor=self.colors["border"],
                             bordercolor=self.colors["border"],
                             arrowcolor=self.colors["text"])
        self.style.map("TCombobox", fieldbackground=[("readonly", self.colors["card_bg"])])

        # Configure Scrollbar style
        self.style.configure("Vertical.TScrollbar",
                             gripcount=0,
                             background=self.colors["border"],
                             darkcolor=self.colors["card_bg"],
                             lightcolor=self.colors["card_bg"],
                             troughcolor=self.colors["bg"],
                             bordercolor=self.colors["bg"],
                             arrowcolor=self.colors["text_secondary"])

    def _create_widgets(self):
        """Build the main interface components."""
        # --- HEADER ---
        header_frame = tk.Frame(self, bg=self.colors["bg"], pady=15, px=20 if hasattr(tk, 'px') else 20)
        header_frame.pack(fill="x")

        title_label = tk.Label(
            header_frame,
            text="🌐 Language Translation Tool",
            font=("Segoe UI", 20, "bold"),
            fg=self.colors["text"],
            bg=self.colors["bg"]
        )
        title_label.pack(side="left")

        subtitle_label = tk.Label(
            header_frame,
            text="Instant Translation • Speech Synthesis • Dual Engine",
            font=("Segoe UI", 9, "italic"),
            fg=self.colors["text_secondary"],
            bg=self.colors["bg"]
        )
        subtitle_label.pack(side="left", padx=15, pady=6)

        # --- MAIN CONTAINER ---
        main_container = tk.Frame(self, bg=self.colors["bg"], px=20 if hasattr(tk, 'px') else 20)
        main_container.pack(fill="both", expand=True, padx=20, pady=5)

        # --- LANGUAGE SELECTION BAR ---
        lang_bar = tk.Frame(main_container, bg=self.colors["card_bg"], relief="flat", bd=1)
        lang_bar.pack(fill="x", pady=(0, 15), ipady=8, ipadx=10)

        # Source Language Box
        src_label = tk.Label(lang_bar, text="From:", font=("Segoe UI", 10, "bold"), fg=self.colors["accent"], bg=self.colors["card_bg"])
        src_label.pack(side="left", padx=(15, 5))

        self.src_lang_var = tk.StringVar(value="Auto Detect")
        self.src_combo = ttk.Combobox(lang_bar, textvariable=self.src_lang_var, values=list(LANGUAGES.keys()), state="readonly", width=18, font=("Segoe UI", 10))
        self.src_combo.pack(side="left", padx=5)

        # Swap Button
        swap_btn = tk.Button(
            lang_bar,
            text="⇄ Swap",
            font=("Segoe UI", 10, "bold"),
            fg=self.colors["text"],
            bg=self.colors["accent"],
            activebackground=self.colors["accent_hover"],
            activeforeground="#ffffff",
            bd=0,
            padx=12,
            pady=4,
            cursor="hand2",
            command=self.swap_languages
        )
        swap_btn.pack(side="left", padx=25)

        # Target Language Box
        tgt_label = tk.Label(lang_bar, text="To:", font=("Segoe UI", 10, "bold"), fg=self.colors["accent"], bg=self.colors["card_bg"])
        tgt_label.pack(side="left", padx=(5, 5))

        self.tgt_lang_var = tk.StringVar(value="Spanish")
        self.tgt_combo = ttk.Combobox(lang_bar, textvariable=self.tgt_lang_var, values=[k for k in LANGUAGES.keys() if k != "Auto Detect"], state="readonly", width=18, font=("Segoe UI", 10))
        self.tgt_combo.pack(side="left", padx=5)

        # Quick Language Preset Buttons
        presets_frame = tk.Frame(lang_bar, bg=self.colors["card_bg"])
        presets_frame.pack(side="right", padx=15)
        
        for lang_name in ["English", "Spanish", "French", "German", "Hindi", "Japanese"]:
            btn = tk.Button(
                presets_frame,
                text=lang_name[:3],
                font=("Segoe UI", 8, "bold"),
                fg=self.colors["text_secondary"],
                bg=self.colors["border"],
                activebackground=self.colors["accent"],
                bd=0,
                padx=6,
                pady=2,
                cursor="hand2",
                command=lambda l=lang_name: self.set_target_preset(l)
            )
            btn.pack(side="left", padx=2)

        # --- PANELS FRAME (SPLIT SCREEN) ---
        panels_frame = tk.Frame(main_container, bg=self.colors["bg"])
        panels_frame.pack(fill="both", expand=True)
        panels_frame.columnconfigure(0, weight=1)
        panels_frame.columnconfigure(1, weight=1)
        panels_frame.rowconfigure(0, weight=1)

        # === LEFT PANEL: SOURCE TEXT ===
        src_card = tk.Frame(panels_frame, bg=self.colors["card_bg"], highlightbackground=self.colors["border"], highlightthickness=1)
        src_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        src_top_bar = tk.Frame(src_card, bg=self.colors["card_bg"], pady=5, padx=10)
        src_top_bar.pack(fill="x")

        src_title = tk.Label(src_top_bar, text="Input Text", font=("Segoe UI", 10, "bold"), fg=self.colors["text"], bg=self.colors["card_bg"])
        src_title.pack(side="left")

        self.char_count_label = tk.Label(src_top_bar, text="0 chars", font=("Segoe UI", 9), fg=self.colors["text_secondary"], bg=self.colors["card_bg"])
        self.char_count_label.pack(side="right")

        self.src_text = ScrolledText(
            src_card,
            wrap="word",
            font=("Segoe UI", 11),
            bg=self.colors["input_bg"],
            fg=self.colors["text"],
            insertbackground=self.colors["accent"],
            bd=0,
            padx=10,
            pady=10,
            relief="flat",
            height=10
        )
        self.src_text.pack(fill="both", expand=True, padx=5, pady=5)
        self.src_text.bind("<KeyRelease>", self.update_char_count)

        # Source Action Toolbar
        src_actions = tk.Frame(src_card, bg=self.colors["card_bg"], pady=6, padx=10)
        src_actions.pack(fill="x")

        clear_btn = tk.Button(src_actions, text="🗑 Clear", font=("Segoe UI", 9), fg=self.colors["text_secondary"], bg=self.colors["card_bg"], activeforeground=self.colors["text"], bd=0, cursor="hand2", command=self.clear_input)
        clear_btn.pack(side="left", padx=(0, 10))

        paste_btn = tk.Button(src_actions, text="📋 Paste", font=("Segoe UI", 9), fg=self.colors["text_secondary"], bg=self.colors["card_bg"], activeforeground=self.colors["text"], bd=0, cursor="hand2", command=self.paste_input)
        paste_btn.pack(side="left", padx=5)

        src_tts_btn = tk.Button(src_actions, text="🔊 Listen", font=("Segoe UI", 9), fg=self.colors["accent"], bg=self.colors["card_bg"], activeforeground=self.colors["accent_hover"], bd=0, cursor="hand2", command=self.speak_source)
        src_tts_btn.pack(side="right")

        # === RIGHT PANEL: TARGET TRANSLATION ===
        tgt_card = tk.Frame(panels_frame, bg=self.colors["card_bg"], highlightbackground=self.colors["border"], highlightthickness=1)
        tgt_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        tgt_top_bar = tk.Frame(tgt_card, bg=self.colors["card_bg"], pady=5, padx=10)
        tgt_top_bar.pack(fill="x")

        tgt_title = tk.Label(tgt_top_bar, text="Translation Output", font=("Segoe UI", 10, "bold"), fg=self.colors["text"], bg=self.colors["card_bg"])
        tgt_title.pack(side="left")

        self.engine_label = tk.Label(tgt_top_bar, text="Ready", font=("Segoe UI", 8, "italic"), fg=self.colors["success"], bg=self.colors["card_bg"])
        self.engine_label.pack(side="right")

        self.tgt_text = ScrolledText(
            tgt_card,
            wrap="word",
            font=("Segoe UI", 11),
            bg=self.colors["input_bg"],
            fg=self.colors["text"],
            insertbackground=self.colors["accent"],
            bd=0,
            padx=10,
            pady=10,
            relief="flat",
            height=10
        )
        self.tgt_text.pack(fill="both", expand=True, padx=5, pady=5)

        # Target Action Toolbar
        tgt_actions = tk.Frame(tgt_card, bg=self.colors["card_bg"], pady=6, padx=10)
        tgt_actions.pack(fill="x")

        self.copy_btn = tk.Button(tgt_actions, text="📋 Copy Translation", font=("Segoe UI", 9, "bold"), fg=self.colors["accent"], bg=self.colors["card_bg"], activeforeground=self.colors["accent_hover"], bd=0, cursor="hand2", command=self.copy_output)
        self.copy_btn.pack(side="left")

        tgt_tts_btn = tk.Button(tgt_actions, text="🔊 Listen", font=("Segoe UI", 9), fg=self.colors["success"], bg=self.colors["card_bg"], activeforeground=self.colors["text"], bd=0, cursor="hand2", command=self.speak_target)
        tgt_tts_btn.pack(side="right")

        # --- TRANSLATE ACTION BUTTON BAR ---
        action_bar = tk.Frame(main_container, bg=self.colors["bg"], pady=12)
        action_bar.pack(fill="x")

        self.translate_btn = tk.Button(
            action_bar,
            text="⚡ Translate Text (Ctrl+Enter)",
            font=("Segoe UI", 11, "bold"),
            fg="#ffffff",
            bg=self.colors["accent"],
            activebackground=self.colors["accent_hover"],
            activeforeground="#ffffff",
            bd=0,
            padx=25,
            pady=8,
            cursor="hand2",
            command=self.on_translate
        )
        self.translate_btn.pack(side="left")

        self.status_label = tk.Label(action_bar, text="", font=("Segoe UI", 9, "italic"), fg=self.colors["text_secondary"], bg=self.colors["bg"])
        self.status_label.pack(side="left", padx=15)

        # --- HISTORY LOG SECTION ---
        history_frame = tk.LabelFrame(
            main_container,
            text="📜 Recent Translation History",
            font=("Segoe UI", 9, "bold"),
            fg=self.colors["text_secondary"],
            bg=self.colors["bg"],
            bd=1,
            relief="solid",
            highlightbackground=self.colors["border"]
        )
        history_frame.pack(fill="x", pady=(10, 10))

        self.history_listbox = tk.Listbox(
            history_frame,
            height=3,
            font=("Segoe UI", 9),
            bg=self.colors["card_bg"],
            fg=self.colors["text"],
            selectbackground=self.colors["accent"],
            bd=0,
            highlightthickness=0
        )
        self.history_listbox.pack(fill="x", side="left", expand=True, padx=5, pady=5)
        self.history_listbox.bind("<Double-Button-1>", self.load_history_item)

        hist_scroll = ttk.Scrollbar(history_frame, orient="vertical", command=self.history_listbox.yview)
        hist_scroll.pack(side="left", fill="y", pady=5)
        self.history_listbox.config(yscrollcommand=hist_scroll.set)

    # --- ACTIONS & LOGIC ---
    def update_char_count(self, event=None):
        count = len(self.src_text.get("1.0", tk.END).strip())
        self.char_count_label.config(text=f"{count} chars")

    def swap_languages(self):
        src = self.src_lang_var.get()
        tgt = self.tgt_lang_var.get()

        if src == "Auto Detect":
            self.src_lang_var.set(tgt)
            self.tgt_lang_var.set("English")
        else:
            self.src_lang_var.set(tgt)
            self.tgt_lang_var.set(src)

        # Swap text contents if available
        src_val = self.src_text.get("1.0", tk.END).strip()
        tgt_val = self.tgt_text.get("1.0", tk.END).strip()
        
        if tgt_val and not tgt_val.startswith("[Translating"):
            self.src_text.delete("1.0", tk.END)
            self.src_text.insert(tk.END, tgt_val)
            self.tgt_text.delete("1.0", tk.END)
            self.tgt_text.insert(tk.END, src_val)
            self.update_char_count()

    def set_target_preset(self, lang_name):
        self.tgt_lang_var.set(lang_name)
        self.on_translate()

    def clear_input(self):
        self.src_text.delete("1.0", tk.END)
        self.tgt_text.delete("1.0", tk.END)
        self.update_char_count()
        self.engine_label.config(text="Ready", fg=self.colors["success"])

    def paste_input(self):
        try:
            clipboard_text = self.clipboard_get()
            self.src_text.insert(tk.END, clipboard_text)
            self.update_char_count()
        except tk.TclError:
            pass

    def copy_output(self):
        output = self.tgt_text.get("1.0", tk.END).strip()
        if output:
            self.clipboard_clear()
            self.clipboard_append(output)
            self.copy_btn.config(text="✓ Copied!", fg=self.colors["success"])
            self.after(2000, lambda: self.copy_btn.config(text="📋 Copy Translation", fg=self.colors["accent"]))

    def speak_source(self):
        text = self.src_text.get("1.0", tk.END).strip()
        if text:
            speak_text(text, self.src_lang_var.get())

    def speak_target(self):
        text = self.tgt_text.get("1.0", tk.END).strip()
        if text:
            speak_text(text, self.tgt_lang_var.get())

    def on_translate(self):
        text = self.src_text.get("1.0", tk.END).strip()
        if not text:
            self.status_label.config(text="⚠️ Please enter text to translate", fg=self.colors["warning"])
            return

        src_lang = self.src_lang_var.get()
        tgt_lang = self.tgt_lang_var.get()

        self.translate_btn.config(state="disabled", text="⏳ Translating...")
        self.status_label.config(text="Fetching translation...", fg=self.colors["text_secondary"])
        self.tgt_text.delete("1.0", tk.END)
        self.tgt_text.insert(tk.END, "Translating... Please wait.")

        # Run translation in a background thread to prevent UI freezing
        def _worker():
            result = translate_text(text, src_lang, tgt_lang)
            self.after(0, lambda: self._on_translation_complete(result))

        threading.Thread(target=_worker, daemon=True).start()

    def _on_translation_complete(self, result):
        self.translate_btn.config(state="normal", text="⚡ Translate Text (Ctrl+Enter)")
        
        translated_text = result.get("translated_text", "")
        engine_used = result.get("engine", "Service")

        self.tgt_text.delete("1.0", tk.END)
        self.tgt_text.insert(tk.END, translated_text)

        self.engine_label.config(text=f"Engine: {engine_used}", fg=self.colors["success"])
        self.status_label.config(text="✓ Translation Complete!", fg=self.colors["success"])

        # Add to history
        hist_entry = f"[{result['source_lang']} ➔ {result['target_lang']}] {self.src_text.get('1.0', tk.END).strip()[:30]}... = {translated_text[:30]}..."
        self.history_records.append((result['source_lang'], result['target_lang'], self.src_text.get("1.0", tk.END).strip(), translated_text))
        self.history_listbox.insert(0, hist_entry)

    def load_history_item(self, event):
        selection = self.history_listbox.curselection()
        if selection:
            index = selection[0]
            # Listbox is inverted (newest at index 0)
            real_index = len(self.history_records) - 1 - index
            if 0 <= real_index < len(self.history_records):
                src_l, tgt_l, src_t, tgt_t = self.history_records[real_index]
                self.src_lang_var.set(src_l)
                self.tgt_lang_var.set(tgt_l)
                self.src_text.delete("1.0", tk.END)
                self.src_text.insert(tk.END, src_t)
                self.tgt_text.delete("1.0", tk.END)
                self.tgt_text.insert(tk.END, tgt_t)
                self.update_char_count()


if __name__ == "__main__":
    app = TranslationApp()
    app.mainloop()
