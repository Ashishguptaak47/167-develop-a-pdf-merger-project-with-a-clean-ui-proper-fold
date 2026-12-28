# PDF Merger Desktop Application

A modern, lightweight Python PDF Merger with a clean Tkinter-based Graphical User Interface (GUI) and CLI capabilities. Powered by `pypdf`.

## Features
- 📄 **Add & Reorder PDFs**: Easily manage input order with Move Up / Move Down buttons.
- ✂️ **Custom Page Ranges**: Merge entire documents or select specific pages (e.g., `1-3, 5, 7-10`).
- ⚡ **Asynchronous Processing**: Multi-threaded execution keeps the UI responsive during file operations.
- 📊 **Progress Tracker**: Visual progress bar and status updates for large merges.
- 🧪 **Comprehensive Tests**: Unit tests using `pytest` for core PDF operations and page range parsers.

## Installation

1. Ensure Python 3.8+ is installed.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Graphical User Interface (GUI)
Run the application directly:
```bash
python main.py
```

### Command Line Interface (CLI)
Merge files directly from the command line:
```bash
python main.py --cli -o output.pdf file1.pdf file2.pdf
```

## Running Tests
Execute unit tests with `pytest`:
```bash
pytest
```
