"""Text from PDF bytes, with page numbers so an excerpt can be traced to its page."""
import pymupdf


def read_pdf(data):
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        return [(n, " ".join(page.get_text().split())) for n, page in enumerate(doc, 1)]
