import os
from typing import List, Dict, Union, Callable, Optional
from pypdf import PdfWriter, PdfReader


def parse_page_range(range_str: str, max_pages: int) -> List[int]:
    """Parses a page range string (e.g., '1-3, 5, 8-10') into 0-indexed page indices."""
    if not range_str or range_str.strip().lower() in ("all", "*"):
        return list(range(max_pages))

    pages = set()
    parts = range_str.split(",")
    for part in parts:
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            try:
                start_s, end_s = part.split("-")
                start = int(start_s) - 1
                end = int(end_s)
                start = max(0, start)
                end = min(max_pages, end)
                if start < end:
                    pages.update(range(start, end))
            except ValueError:
                continue
        else:
            try:
                idx = int(part) - 1
                if 0 <= idx < max_pages:
                    pages.add(idx)
            except ValueError:
                continue

    return sorted(list(pages))


class PDFMergerEngine:
    """Core engine to handle PDF reading and merging operations."""

    @staticmethod
    def get_pdf_info(file_path: str) -> Dict[str, Union[str, int]]:
        """Reads metadata and total page count of a PDF file."""
        if not os.path.isfile(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        reader = PdfReader(file_path)
        return {
            "path": file_path,
            "filename": os.path.basename(file_path),
            "pages": len(reader.pages)
        }

    @staticmethod
    def merge(
        items: List[Dict[str, str]],
        output_path: str,
        progress_callback: Optional[Callable[[int, int], None]] = None
    ) -> str:
        """
        Merges a list of PDF items into a single PDF output.
        Each item dict should have: {'path': str, 'page_range': str}
        """
        writer = PdfWriter()
        total_items = len(items)

        for idx, item in enumerate(items):
            path = item["path"]
            page_range_str = item.get("page_range", "all")
            
            reader = PdfReader(path)
            total_pdf_pages = len(reader.pages)
            selected_pages = parse_page_range(page_range_str, total_pdf_pages)
            
            for page_idx in selected_pages:
                writer.add_page(reader.pages[page_idx])
            
            if progress_callback:
                progress_callback(idx + 1, total_items)

        with open(output_path, "wb") as out_file:
            writer.write(out_file)

        return output_path
