import fitz
from pathlib import Path


DOCS_DIR = Path("docs")


def parse_pdf(pdf_path):
    document = fitz.open(pdf_path)
    extracted_pages = []

    for page_number, page in enumerate(document, start=1):
        text = page.get_text("text")
        tables = page.find_tables()

        table_text = ""

        for table in tables.tables:
            extracted_table = table.extract()

            if extracted_table:
                table_text += "\n[TABLE]\n"

                for row in extracted_table:
                    table_text += " | ".join(
                        str(cell) if cell is not None else ""
                        for cell in row
                    ) + "\n"

        combined_text = text + "\n" + table_text

        if combined_text.strip():
            extracted_pages.append({
                "text": combined_text,
                "source": pdf_path.name,
                "page": page_number
            })

    return extracted_pages


def parse_all_pdfs():
    all_pages = []

    pdf_files = list(DOCS_DIR.glob("*.pdf"))

    if not pdf_files:
        print("No PDFs found in docs folder.")
        return []

    for pdf_path in pdf_files:
        print(f"Parsing: {pdf_path.name}")

        pages = parse_pdf(pdf_path)
        all_pages.extend(pages)

        print(f"Extracted {len(pages)} pages.")

    return all_pages


if __name__ == "__main__":
    pages = parse_all_pdfs()

    print(f"\nTotal pages extracted: {len(pages)}")

    for page in pages[:3]:
        print("\n" + "=" * 50)
        print(f"Source: {page['source']} | Page: {page['page']}")
        print(page["text"][:500])