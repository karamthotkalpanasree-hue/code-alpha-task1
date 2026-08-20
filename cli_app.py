"""
Language Translation Tool - Command Line Interface (CLI)
Translate text directly from the terminal or interactively using Python.
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from translator_engine import LANGUAGES, translate_text, speak_text


def print_banner():
    print("=" * 60)
    print("      🌐 GLOBAL TRANSLATE AI - PYTHON CLI TOOL      ")
    print("=" * 60)


def interactive_mode():
    print_banner()
    print("Available Commands:")
    print("  - Type text and press Enter to translate")
    print("  - Type 'langs' to list supported languages")
    print("  - Type 'src <lang>' to change source language")
    print("  - Type 'tgt <lang>' to change target language")
    print("  - Type 'speak' to listen to last translation")
    print("  - Type 'exit' or 'quit' to close\n")

    src_lang = "Auto Detect"
    tgt_lang = "Spanish"
    last_translation = ""

    while True:
        try:
            prompt = f"[{src_lang} ➔ {tgt_lang}] Enter text: "
            user_input = input(prompt).strip()

            if not user_input:
                continue

            cmd_lower = user_input.lower()

            if cmd_lower in ["exit", "quit", "q"]:
                print("\nGoodbye!")
                break

            elif cmd_lower == "langs":
                print("\nSupported Languages:")
                for name in sorted(LANGUAGES.keys()):
                    if name != "Auto Detect":
                        print(f"  • {name}")
                print()
                continue

            elif cmd_lower.startswith("src "):
                new_src = user_input[4:].strip().title()
                if new_src in LANGUAGES or new_src == "Auto Detect":
                    src_lang = new_src
                    print(f"✓ Source language set to: {src_lang}\n")
                else:
                    print(f"❌ Unknown language '{new_src}'. Type 'langs' to see valid options.\n")
                continue

            elif cmd_lower.startswith("tgt "):
                new_tgt = user_input[4:].strip().title()
                if new_tgt in LANGUAGES and new_tgt != "Auto Detect":
                    tgt_lang = new_tgt
                    print(f"✓ Target language set to: {tgt_lang}\n")
                else:
                    print(f"❌ Unknown language '{new_tgt}'. Type 'langs' to see valid options.\n")
                continue

            elif cmd_lower == "speak":
                if last_translation:
                    print("🔊 Speaking translation...")
                    speak_text(last_translation, tgt_lang)
                else:
                    print("⚠️ No previous translation to speak.")
                continue

            # Translate text
            result = translate_text(user_input, src_lang, tgt_lang)
            last_translation = result["translated_text"]

            print("-" * 50)
            print(f"Original ({result['source_lang']}): {user_input}")
            print(f"Translated ({result['target_lang']}): {last_translation}")
            print(f"Service: {result['engine']}")
            print("-" * 50 + "\n")

        except KeyboardInterrupt:
            print("\nExiting.")
            break


if __name__ == "__main__":
    if len(sys.argv) > 1:
        text = " ".join(sys.argv[1:])
        res = translate_text(text, "Auto Detect", "Spanish")
        print(f"Translated (Spanish): {res['translated_text']}")
    else:
        interactive_mode()
