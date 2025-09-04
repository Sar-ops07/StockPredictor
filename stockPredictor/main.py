import argparse
import sys

def main():
    parser = argparse.ArgumentParser(
        description="ATH Breakout Detector - choose UI mode."
    )
    parser.add_argument(
        "--mode",
        choices=["single", "file", "unified"],
        default="unified",
        help="UI mode: 'single' for manual symbols, 'file' for CSV/XLSX upload, 'unified' to choose inside the app"
    )
    args = parser.parse_args()

    try:
        if args.mode == "single":
            from ui.tkinter_single import main as single_main
            single_main()
        elif args.mode == "file":
            from ui.tkinter_file import main as file_main
            file_main()
        else:
            # unified by default
            from ui.unified_app import main as unified_main
            unified_main()
    except ModuleNotFoundError as e:
        print("Module import error:", e, file=sys.stderr)
        print(
            "Make sure your project structure is:\n"
            "  app.py\n"
            "  ui/\n"
            "    __init__.py\n"
            "    tkinter_single.py\n"
            "    tkinter_file.py\n"
            "    unified_app.py\n",
            file=sys.stderr
        )
        sys.exit(1)

if __name__ == "__main__":
    main()
