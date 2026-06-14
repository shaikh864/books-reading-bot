import os
import json
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types
from pypdf import PdfReader

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if api_key is None:
    print("Error: GEMINI_API_KEY not found.")
    print("Create a .env file and add GEMINI_API_KEY=your_key")
    exit()

client = genai.Client(api_key=api_key)


def get_embedding(text):
    try:
        result = client.models.embed_content(
            model="gemini-embedding-2",
            contents=text,
            config=types.EmbedContentConfig(output_dimensionality=768)
        )
        return result.embeddings[0].values

    except errors.APIError as e:
        print("Embedding error:")
        print(e)
        exit()


def extract_text_from_pdf(file_path):
    reader = PdfReader(file_path)
    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text()

        if page_text is not None and page_text.strip() != "":
            pages.append({
                "page_number": page_number,
                "text": page_text.strip()
            })

    return pages


def load_pdf_files():
    data_folder = Path("data")
    documents = []

    pdf_files = list(data_folder.glob("*.pdf"))

    if len(pdf_files) == 0:
        print("Error: no PDF files found inside data folder.")
        exit()

    for file_path in pdf_files:
        print("Reading PDF:", file_path.name)

        pages = extract_text_from_pdf(file_path)
        total_chars = sum(len(page["text"]) for page in pages)

        print("Pages with text:", len(pages))
        print("Characters extracted:", total_chars)

        if total_chars == 0:
            print("Warning: no readable text found in", file_path.name)
            print("This PDF may be scanned/image-based.")

        documents.append({
            "source": file_path.name,
            "pages": pages
        })

    return documents


def split_text_into_chunks(text, max_words=90, overlap_words=20):
    words = text.split()
    chunks = []

    step = max_words - overlap_words

    for i in range(0, len(words), step):
        chunk_words = words[i:i + max_words]
        chunk = " ".join(chunk_words)

        if len(chunk.strip()) > 45:
            chunks.append(chunk)

    return chunks


def make_chunks(documents):
    chunks = []

    for document in documents:
        source = document["source"]

        for page in document["pages"]:
            page_number = page["page_number"]
            text = page["text"]

            page_chunks = split_text_into_chunks(text)

            for number, chunk in enumerate(page_chunks, start=1):
                chunks.append({
                    "source": source,
                    "page_number": page_number,
                    "chunk_number": number,
                    "chunk": chunk
                })

    return chunks


documents = load_pdf_files()
chunks = make_chunks(documents)

index = []

print("\nBuilding Books and Reading PDF index...")
print("Total chunks:", len(chunks))

if len(chunks) == 0:
    print("Error: zero chunks created.")
    print("Check if your PDF is inside the data folder.")
    exit()

for number, item in enumerate(chunks, start=1):
    print("Creating embedding", number, "of", len(chunks))

    text_for_embedding = (
        "task: question answering | "
        "topic: books, reading, reading habits, book recommendations | "
        "source: " + item["source"] + " | "
        "page: " + str(item["page_number"]) + " | "
        "text: " + item["chunk"]
    )

    embedding = get_embedding(text_for_embedding)

    index.append({
        "source": item["source"],
        "page_number": item["page_number"],
        "chunk_number": item["chunk_number"],
        "chunk": item["chunk"],
        "embedding": embedding
    })

    time.sleep(0.5)

with open("books_index.json", "w", encoding="utf-8") as file:
    json.dump(index, file, ensure_ascii=False)

print("\nDone. Saved Books index as books_index.json")