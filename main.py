"""
Language Translation Tool - Main Entry Launcher
Choose interface mode: Desktop GUI (Tkinter), Web Application (Browser), or CLI.
"""

import sys
import os
import argparse

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def main():
    parser = argparse.ArgumentParser(description="Language Translation Tool Launcher")
    parser.add_argument("--mode", choices=["gui", "web", "cli"], default="gui", help="Interface mode to launch (gui, web, or cli)")
    args = parser.parse_args()

    if args.mode == "gui":
        print("Launching Desktop GUI (Tkinter)...")
        from gui_app import TranslationApp
        app = TranslationApp()
        app.mainloop()

    elif args.mode == "web":
        print("Starting Web Server...")
        from web_app import run_web_server
        run_web_server()

    elif args.mode == "cli":
        from cli_app import interactive_mode
        interactive_mode()

if __name__ == "__main__":
    main()
