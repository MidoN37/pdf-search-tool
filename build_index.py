# build_index.py
import os
from pypdf import PdfReader
from whoosh.index import create_in, exists_in
from whoosh.fields import Schema, TEXT, NUMERIC
import shutil

# --- Configuration ---
PDF_PATH = "public/Merged_Official_Bulletins.pdf"
INDEX_DIR = "pdf_index"

def create_search_index():
    schema = Schema(
        page_number=NUMERIC(stored=True, unique=True),
        content=TEXT(stored=True)
    )

    if os.path.exists(INDEX_DIR):
        print(f"Index directory '{INDEX_DIR}' already exists. Deleting it to rebuild.")
        shutil.rmtree(INDEX_DIR)
        
    os.makedirs(INDEX_DIR)
    print(f"Created new index directory: {INDEX_DIR}")

    ix = create_in(INDEX_DIR, schema)
    writer = ix.writer(procs=4, multisegment=True, limitmb=256)

    print(f"Opening PDF: {PDF_PATH}")
    try:
        reader = PdfReader(PDF_PATH)
        num_pages = len(reader.pages)
        print(f"PDF has {num_pages} pages. Starting indexing...")

        for i, page in enumerate(reader.pages):
            page_num = i + 1
            text = page.extract_text()
            if text:
                writer.add_document(page_number=page_num, content=text)
                if page_num % 100 == 0:
                    print(f"  -> Indexed page {page_num}/{num_pages}")
        
        print("Committing changes to the index...")
        writer.commit()
        print("\n✅ Indexing complete!")

    except FileNotFoundError:
        print(f"❌ ERROR: File not found at {PDF_PATH}. Make sure 'Merged_Official_Bulletins.pdf' is inside the 'public' folder.")
    except Exception as e:
        print(f"❌ An unexpected error occurred: {e}")

if __name__ == "__main__":
    create_search_index()