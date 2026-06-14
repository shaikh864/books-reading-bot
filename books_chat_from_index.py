import os
import json
import math

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if api_key is None:
    print("Error: GEMINI_API_KEY not found.")
    print("Create a .env file and add GEMINI_API_KEY=your_key")
    exit()

client = genai.Client(api_key=api_key)


def get_embedding(text):
    try:
        query_text = "task: question answering | topic: books and reading | query: " + text

        result = client.models.embed_content(
            model="gemini-embedding-2",
            contents=query_text,
            config=types.EmbedContentConfig(output_dimensionality=768)
        )

        return result.embeddings[0].values

    except errors.APIError as e:
        print("Embedding error:")
        print(e)
        exit()


def cosine_similarity(vector_a, vector_b):
    dot_product = 0
    length_a = 0
    length_b = 0

    for a, b in zip(vector_a, vector_b):
        dot_product += a * b
        length_a += a * a
        length_b += b * b

    length_a = math.sqrt(length_a)
    length_b = math.sqrt(length_b)

    if length_a == 0 or length_b == 0:
        return 0

    return dot_product / (length_a * length_b)


def load_index():
    try:
        with open("books_index.json", "r", encoding="utf-8") as file:
            index = json.load(file)

        return index

    except FileNotFoundError:
        print("Error: books_index.json not found.")
        print("Run build_books_index.py first.")
        exit()


def normalize_question(question):
    q = question.lower().strip()

    replacements = {
        "beginner books": "books for beginners",
        "new reader": "beginner reader",
        "start reading": "reading habit beginner",
        "habit": "reading habit",
        "routine": "reading routine",
        "urdu": "urdu reading",
        "english": "english reading",
        "notes": "book notes note taking",
        "note taking": "book notes note taking",
        "book club": "book club discussion questions",
        "fiction": "fiction genre",
        "non fiction": "nonfiction genre",
        "non-fiction": "nonfiction genre",
        "self help": "self-help books",
        "fantasy": "fantasy books",
        "mystery": "mystery books",
        "classics": "classic literature"
    }

    for short_text, full_text in replacements.items():
        if short_text in q and full_text not in q:
            q = q.replace(short_text, full_text)

    return q


def keyword_bonus(question, chunk):
    question_lower = normalize_question(question)
    chunk_lower = chunk.lower()

    bonus = 0

    important_words = [
        "book", "books", "reading", "reader", "beginner", "intermediate", "advanced",
        "genre", "fiction", "nonfiction", "fantasy", "mystery", "romance", "thriller",
        "classic", "literature", "self-help", "history", "biography", "poetry",
        "habit", "routine", "plan", "schedule", "notes", "note-taking", "summary",
        "book club", "discussion", "questions", "recommendation", "recommend",
        "student", "school", "college", "university", "pakistan", "urdu", "english",
        "budget", "library", "used books", "children", "teen", "adult", "level",
        "slow reader", "fast reader", "focus", "memory", "comprehension"
    ]

    for word in important_words:
        if word in question_lower and word in chunk_lower:
            bonus += 0.04

    return bonus


def retrieve_chunks(question, index, top_k=7, minimum_score=0.25):
    normalized_question = normalize_question(question)
    question_embedding = get_embedding(normalized_question)

    results = []

    for item in index:
        similarity = cosine_similarity(question_embedding, item["embedding"])
        final_score = similarity + keyword_bonus(question, item["chunk"])

        if final_score >= minimum_score:
            results.append({
                "source": item["source"],
                "page_number": item.get("page_number", "N/A"),
                "chunk_number": item.get("chunk_number", 0),
                "chunk": item["chunk"],
                "similarity": similarity,
                "final_score": final_score
            })

    results = sorted(results, key=lambda item: item["final_score"], reverse=True)

    return results[:top_k]


def build_prompt(question, retrieved_chunks):
    context = ""

    for item in retrieved_chunks:
        context += "Source: " + item["source"] + "\n"
        context += "Page: " + str(item["page_number"]) + "\n"
        context += "Chunk: " + str(item["chunk_number"]) + "\n"
        context += item["chunk"] + "\n\n"

    prompt = f"""
You are a helpful Books and Reading RAG assistant.

Use only the context below to answer the question.
Do not use outside knowledge.

If the answer is not in the context, say:
"I could not find this in the provided Books and Reading PDF data."

Rules:
- Be friendly, clear, and practical.
- Help users choose books according to level, interest, genre, and reading goals.
- If the user is a beginner, suggest easy and realistic reading steps.
- If Pakistan context appears in the context, include Pakistan-specific guidance such as budget, libraries, used books, English/Urdu reading path, or local availability.
- Do not provide copyrighted book text or long summaries.
- You may give safe short guidance, reading plans, genre explanation, and book-selection advice.
- If recommending books, make it clear whether the PDF gives exact titles or only category guidance.
- If the PDF does not contain exact book names, do not invent a list of titles.
- Keep the answer organized with short headings or bullet points when useful.

Context:
{context}

Question:
{question}

Answer:
"""

    return prompt


def ask_gemini(prompt):
    models_to_try = [
        "gemini-2.5-flash",
        "gemini-flash-latest",
        "gemini-2.0-flash"
    ]

    for model_name in models_to_try:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.3
                )
            )

            if response.text is not None:
                return response.text, model_name

        except errors.ServerError:
            print("Model busy:", model_name)
            print("Trying next model...")

        except errors.APIError as e:
            print("API error with model:", model_name)
            print(e)
            print("Trying next model...")

    return "Sorry, Gemini is busy or unavailable right now. Please try again.", "None"


index = load_index()

print("Books and Reading RAG Bot is ready.")
print("Loaded saved index from books_index.json.")
print("Type 'exit' to stop.\n")

while True:
    question = input("Ask a books or reading question: ")

    if question.lower().strip() == "exit":
        print("Goodbye!")
        break

    retrieved_chunks = retrieve_chunks(question, index)

    if len(retrieved_chunks) == 0:
        print("\nSorry, I could not find this topic in your Books and Reading PDF data.")
        print("-" * 60)
        continue

    print("\nRetrieved sources:")

    for item in retrieved_chunks:
        similarity_percent = round(item["similarity"] * 100)
        final_percent = round(item["final_score"] * 100)

        print(
            "- Similarity "
            + str(similarity_percent)
            + "%, final score "
            + str(final_percent)
            + "% from "
            + item["source"]
            + ", page "
            + str(item["page_number"])
            + ", chunk "
            + str(item["chunk_number"])
        )

        print("  " + item["chunk"][:180] + "...")

    final_prompt = build_prompt(question, retrieved_chunks)

    answer, model_used = ask_gemini(final_prompt)

    print("\nAI Answer:")
    print(answer)
    print("\nModel used:", model_used)
    print("-" * 60)