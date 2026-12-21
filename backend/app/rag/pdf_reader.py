from pypdf import PdfReader


def read_pages(pdf_file):
    """Reads a pdf, return each page with its number and its text as a list of dictionaries."""
    # pdf_file can be a path or an open file, like an uploaded file
    reader = PdfReader(pdf_file)
    pages = []
    for page_number, pdf_page in enumerate(reader.pages, start=1):
        page_text = pdf_page.extract_text()
        page = {"page_number": page_number, "text": page_text}
        pages.append(page)
    return pages


'''
Why not extract all the text at once?
Because we would lose the page numbers, and then we couldn't show the user where an answer comes from."
'''