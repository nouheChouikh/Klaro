from pypdf import PdfWriter

from app.rag.pdf_reader import read_pages


def test_page_numbers_start_at_1(tmp_path):
    pdf_path = tmp_path / "three_pages.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    writer.add_blank_page(width=200, height=200)
    writer.add_blank_page(width=200, height=200)
    writer.write(pdf_path)

    pages = read_pages(pdf_path)

    page_numbers = [page["page_number"] for page in pages]
    assert page_numbers == [1, 2, 3]
