import pytest
import os
tempfile = __import__('tempfile')
from pypdf import PdfWriter
from pdf_merger.core import parse_page_range, PDFMergerEngine


@pytest.fixture
def create_sample_pdfs():
    temp_dir = tempfile.mkdtemp()
    file1 = os.path.join(temp_dir, "sample1.pdf")
    file2 = os.path.join(temp_dir, "sample2.pdf")
    
    # Create sample1 with 3 pages
    writer1 = PdfWriter()
    for _ in range(3):
        writer1.add_blank_page(width=100, height=100)
    with open(file1, "wb") as f:
        writer1.write(f)
        
    # Create sample2 with 2 pages
    writer2 = PdfWriter()
    for _ in range(2):
        writer2.add_blank_page(width=100, height=100)
    with open(file2, "wb") as f:
        writer2.write(f)
        
    yield file1, file2, temp_dir
    
    # Cleanup
    for f in [file1, file2]:
        if os.path.exists(f):
            os.remove(f)


def test_parse_page_range():
    assert parse_page_range("all", 5) == [0, 1, 2, 3, 4]
    assert parse_page_range("1-3", 5) == [0, 1, 2]
    assert parse_page_range("1, 3, 5", 5) == [0, 2, 4]
    assert parse_page_range("2-4, 5", 5) == [1, 2, 3, 4]
    assert parse_page_range("invalid", 5) == []


def test_pdf_info(create_sample_pdfs):
    file1, file2, _ = create_sample_pdfs
    info1 = PDFMergerEngine.get_pdf_info(file1)
    assert info1["pages"] == 3
    assert info1["filename"] == "sample1.pdf"


def test_pdf_merge(create_sample_pdfs):
    file1, file2, temp_dir = create_sample_pdfs
    output_path = os.path.join(temp_dir, "merged.pdf")
    
    items = [
        {"path": file1, "page_range": "1-2"},  # 2 pages
        {"path": file2, "page_range": "all"}   # 2 pages
    ]
    
    PDFMergerEngine.merge(items, output_path)
    
    assert os.path.exists(output_path)
    output_info = PDFMergerEngine.get_pdf_info(output_path)
    assert output_info["pages"] == 4
