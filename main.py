import sys
import argparse
from pdf_merger.core import PDFMergerEngine


def run_cli():
    parser = argparse.ArgumentParser(description="PDF Merger Tool")
    parser.add_argument("--cli", action="store_true", help="Run in CLI mode")
    parser.add_argument("-o", "--output", required=False, help="Output PDF file path")
    parser.add_argument("files", nargs="*", help="Input PDF files to merge")
    
    args = parser.parse_args()
    
    if args.cli:
        if not args.output:
            print("Error: Output file required in CLI mode (-o output.pdf)")
            sys.exit(1)
        if not args.files:
            print("Error: No input files provided.")
            sys.exit(1)
            
        items = [{"path": f, "page_range": "all"} for f in args.files]
        print(f"Merging {len(items)} files into {args.output}...")
        try:
            PDFMergerEngine.merge(items, args.output)
            print("Successfully merged!")
        except Exception as e:
            print(f"Error: {e}")
            sys.exit(1)
    else:
        # Launch GUI
        from pdf_merger.gui import PDFMergerGUI
        app = PDFMergerGUI()
        app.mainloop()


if __name__ == "__main__":
    run_cli()
