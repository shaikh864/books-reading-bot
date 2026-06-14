import os
import json
import math

import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

# ----------------------------
# Page setup
# ----------------------------

st.set_page_config(
    page_title="Books & Reading Assistant",
    page_icon="📚",
    layout="wide"
)

# ----------------------------
# Custom GUI CSS
# ----------------------------

st.markdown(
    """
    <style>
    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(circle at top left, rgba(255, 214, 165, 0.45), transparent 28%),
            radial-gradient(circle at top right, rgba(160, 196, 255, 0.35), transparent 24%),
            linear-gradient(135deg, #fff7ed 0%, #fef3c7 42%, #f5e7d0 100%);
    }

    [data-testid="stHeader"] {
        background: rgba(255, 247, 237, 0);
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    .library-hero {
        background: linear-gradient(135deg, #3b2414 0%, #6b3f22 45%, #9a6432 100%);
        padding: 34px;
        border-radius: 30px;
        color: #fff7ed;
        margin-bottom: 24px;
        box-shadow: 0px 16px 38px rgba(80, 45, 20, 0.32);
        border: 1px solid rgba(255,255,255,0.18);
    }

    .library-hero h1 {
        font-size: 48px;
        margin-bottom: 8px;
        letter-spacing: -1px;
        color: #fff7ed !important;
    }

    .library-hero p {
        font-size: 18px;
        color: #fde68a !important;
        margin-bottom: 0;
        max-width: 900px;
    }

    .reading-card {
        background: rgba(255, 255, 255, 0.86);
        padding: 22px;
        border-radius: 24px;
        border: 1px solid rgba(120, 73, 35, 0.16);
        box-shadow: 0px 10px 24px rgba(92, 52, 23, 0.10);
        min-height: 160px;
        backdrop-filter: blur(8px);
    }

    .reading-card h3 {
        margin-top: 0;
        color: #3b2414 !important;
        font-size: 22px;
    }

    .reading-card p {
        color: #6b4f3a !important;
        font-size: 15px;
        line-height: 1.5;
    }

    .mini-label {
        display: inline-block;
        background: #fef3c7;
        color: #7c2d12 !important;
        padding: 6px 12px;
        border-radius: 999px;
        font-size: 13px;
        font-weight: 700;
        margin-bottom: 8px;
        border: 1px solid #fed7aa;
    }

    .source-box {
        background: #fffaf0;
        padding: 16px;
        border-radius: 18px;
        border-left: 6px solid #8b5a2b;
        margin-bottom: 14px;
        box-shadow: 0px 6px 16px rgba(90, 50, 20, 0.08);
        color: #3b2414 !important;
    }

    .source-box * {
        color: #3b2414 !important;
    }

    /* SIDEBAR */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #2f1b0c 0%, #5a3217 100%);
    }

    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label {
        color: #fff7ed !important;
    }

    .sidebar-title {
        font-size: 28px;
        font-weight: 900;
        margin-bottom: 4px;
        color: #fff7ed !important;
    }

    .sidebar-subtitle {
        color: #fde68a !important;
        font-size: 14px;
        margin-bottom: 18px;
    }

    /* FIX QUICK PROMPT BUTTONS */
    section[data-testid="stSidebar"] div.stButton > button {
        background: #fff7ed !important;
        color: #3b2414 !important;
        border: 1px solid rgba(255,255,255,0.25);
        border-radius: 16px;
        padding: 12px;
        font-weight: 800;
        white-space: normal;
        min-height: 54px;
        text-align: left;
    }

    section[data-testid="stSidebar"] div.stButton > button * {
        color: #3b2414 !important;
    }

    section[data-testid="stSidebar"] div.stButton > button:hover {
        background: #fde68a !important;
        color: #3b2414 !important;
        border: 1px solid #fde68a;
    }

    section[data-testid="stSidebar"] div.stButton > button:hover * {
        color: #3b2414 !important;
    }

    /* SELECT BOX FIX */
    section[data-testid="stSidebar"] [data-baseweb="select"] * {
        color: #3b2414 !important;
    }

    section[data-testid="stSidebar"] [data-testid="stSelectbox"] label {
        color: #fff7ed !important;
    }

    /* NORMAL BUTTONS */
    div.stButton > button {
        border-radius: 16px;
        border: 1px solid #d6b98c;
        background-color: #fffaf0;
        color: #3b2414 !important;
        font-weight: 700;
    }

    div.stButton > button * {
        color: #3b2414 !important;
    }

    div.stButton > button:hover {
        background-color: #8b5a2b;
        color: white !important;
        border: 1px solid #8b5a2b;
    }

    div.stButton > button:hover * {
        color: white !important;
    }

    /* CHAT MESSAGE COLORS */
    [data-testid="stChatMessage"] {
        background: rgba(255, 250, 240, 0.92) !important;
        border-radius: 22px !important;
        padding: 14px !important;
        border: 1px solid rgba(120, 73, 35, 0.18) !important;
        box-shadow: 0px 8px 20px rgba(92, 52, 23, 0.08);
        margin-bottom: 14px;
    }

    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] div,
    [data-testid="stChatMessage"] span,
    [data-testid="stChatMessage"] li,
    [data-testid="stChatMessage"] strong {
        color: #3b2414 !important;
    }

    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] * {
        color: #3b2414 !important;
    }

    h1, h2, h3, h4, h5, h6 {
        color: #3b2414;
    }

    p, li, label {
        color: #3b2414;
    }

    [data-testid="stChatInput"] {
        background: rgba(255, 250, 240, 0.95) !important;
        border-radius: 22px !important;
    }

    [data-testid="stChatInput"] textarea {
        color: #3b2414 !important;
        background-color: #fffaf0 !important;
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: #8b6b52 !important;
    }

    input,
    textarea {
        color: #3b2414 !important;
        background-color: #fffaf0 !important;
    }

    input::placeholder,
    textarea::placeholder {
        color: #8b6b52 !important;
    }

    [data-testid="stExpander"] {
        background: rgba(255, 250, 240, 0.86);
        border-radius: 18px;
        border: 1px solid rgba(120, 73, 35, 0.18);
    }

    [data-testid="stExpander"] * {
        color: #3b2414 !important;
    }

    .stCaptionContainer {
        color: #6b4f3a !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# ----------------------------
# Hero section
# ----------------------------

st.markdown(
    """
    <div class="library-hero">
        <div class="mini-label">📖 Personal Reading Guide</div>
        <h1>Books & Reading Assistant</h1>
        <p>
        Ask for reading plans, beginner guidance, genre selection, note-taking methods,
        book club questions, English/Urdu reading help, and Pakistan-friendly reading advice.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

# ----------------------------
# API setup
# ----------------------------

load_dotenv()

api_key = None

try:
    api_key = st.secrets["GEMINI_API_KEY"]
except Exception:
    api_key = os.getenv("GEMINI_API_KEY")

if api_key is None:
    st.error("GEMINI_API_KEY not found. Add it to your .env file.")
    st.stop()

client = genai.Client(api_key=api_key)

# ----------------------------
# Backend functions
# ----------------------------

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
        st.error("Embedding error:")
        st.write(e)
        st.stop()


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


@st.cache_data
def load_index():
    try:
        with open("books_index.json", "r", encoding="utf-8") as file:
            index = json.load(file)

        return index

    except FileNotFoundError:
        st.error("books_index.json not found. Run build_books_index.py first.")
        st.stop()


def handle_small_talk(question):
    q = question.lower().strip()

    if q in ["hi", "hello", "hey", "salam", "aoa", "assalamualaikum", "assalamu alaikum"]:
        return "Hello! I am your Books & Reading Assistant. Tell me your reading level or interest, and I’ll guide you."

    if q in ["who are you", "what are you", "what can you do", "help"]:
        return "I help with reading plans, book selection, genres, notes, reading habits, and book club questions using your Books and Reading PDF dataset."

    if q in ["how are you", "how r u", "how are u"]:
        return "I am doing great and ready to help you build a better reading habit."

    return None


def normalize_question(question):
    q = question.lower().strip()

    replacements = {
        "beginner books": "books for beginners",
        "new reader": "beginner reader",
        "start reading": "reading habit beginner",
        "habit": "reading habit",
        "routine": "reading routine",
        "notes": "book notes note taking",
        "note taking": "book notes note taking",
        "book club": "book club discussion questions",
        "urdu": "urdu reading",
        "english": "english reading",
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


def build_prompt(question, retrieved_chunks, reading_level, reading_goal, preferred_language):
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

User reading profile:
- Reading level: {reading_level}
- Reading goal: {reading_goal}
- Preferred language/path: {preferred_language}

If the answer is not in the context, say:
"I could not find this in the provided Books and Reading PDF data."

Rules:
- Be friendly, clear, and practical.
- Adapt the answer to the user's reading level, goal, and language preference.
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
            continue

        except errors.APIError:
            continue

    return "Sorry, Gemini is busy or unavailable right now. Please try again.", "None"


# ----------------------------
# Load index
# ----------------------------

index = load_index()

# ----------------------------
# Sidebar
# ----------------------------

with st.sidebar:
    st.markdown('<div class="sidebar-title">📚 Reading Desk</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-subtitle">Customize the assistant response</div>', unsafe_allow_html=True)

    st.divider()

    reading_level = st.selectbox(
        "Reading level",
        ["Beginner", "Intermediate", "Advanced", "Not sure"]
    )

    reading_goal = st.selectbox(
        "Reading goal",
        [
            "Build a reading habit",
            "Improve English",
            "Read for university",
            "Read for fun",
            "Prepare for book club",
            "Improve focus",
            "Learn note-taking"
        ]
    )

    preferred_language = st.selectbox(
        "Language path",
        [
            "English",
            "Urdu",
            "English + Urdu",
            "No preference"
        ]
    )

    st.divider()

    st.subheader("Quick Prompts")

    quick_questions = [
        "I am a beginner. How should I start reading?",
        "Suggest a 7-day reading plan.",
        "Which genre should I choose?",
        "How do I take notes while reading?",
        "Give me book club discussion questions.",
        "How can I improve English through reading?",
        "How can I buy books on a budget in Pakistan?"
    ]

    for q in quick_questions:
        if st.button(q):
            st.session_state.quick_question = q

    st.divider()

    if st.button("Clear chat"):
        st.session_state.messages = []
        st.session_state.quick_question = None
        st.rerun()

# ----------------------------
# Main cards
# ----------------------------

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(
        """
        <div class="reading-card">
            <div class="mini-label">Start here</div>
            <h3>🌱 Beginner Reading</h3>
            <p>Get simple plans, easy reading habits, realistic daily targets, and guidance for new readers.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

with col2:
    st.markdown(
        """
        <div class="reading-card">
            <div class="mini-label">Find your taste</div>
            <h3>🧭 Genre Guide</h3>
            <p>Explore fiction, nonfiction, fantasy, mystery, classics, self-help, history, and more.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

with col3:
    st.markdown(
        """
        <div class="reading-card">
            <div class="mini-label">Read smarter</div>
            <h3>📝 Notes & Book Club</h3>
            <p>Ask for note-taking methods, discussion questions, reflection prompts, and reading summaries.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

st.markdown("---")

# ----------------------------
# Chat UI
# ----------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "quick_question" not in st.session_state:
    st.session_state.quick_question = None

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

typed_question = st.chat_input("Ask about books, reading plans, genres, notes, or book clubs...")

question = None

if typed_question:
    question = typed_question

elif st.session_state.quick_question:
    question = st.session_state.quick_question
    st.session_state.quick_question = None

if question:
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        small_talk_answer = handle_small_talk(question)

        if small_talk_answer is not None:
            st.write(small_talk_answer)

            st.session_state.messages.append({
                "role": "assistant",
                "content": small_talk_answer
            })

        else:
            with st.spinner("Searching Books and Reading PDF data..."):
                retrieved_chunks = retrieve_chunks(question, index)

                if len(retrieved_chunks) == 0:
                    answer = "Sorry, I could not find this topic in the Books and Reading PDF data."
                    st.write(answer)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                else:
                    final_prompt = build_prompt(
                        question,
                        retrieved_chunks,
                        reading_level,
                        reading_goal,
                        preferred_language
                    )

                    answer, model_used = ask_gemini(final_prompt)

                    st.write(answer)

                    st.caption("Model used: " + model_used)

                    with st.expander("📄 View retrieved PDF sources"):
                        for item in retrieved_chunks:
                            similarity_percent = round(item["similarity"] * 100)
                            final_percent = round(item["final_score"] * 100)

                            st.markdown(
                                f"""
                                <div class="source-box">
                                    <b>Source:</b> {item["source"]}<br>
                                    <b>Page:</b> {item["page_number"]}<br>
                                    <b>Chunk:</b> {item["chunk_number"]}<br>
                                    <b>Similarity:</b> {similarity_percent}%<br>
                                    <b>Final score:</b> {final_percent}%
                                </div>
                                """,
                                unsafe_allow_html=True
                            )

                            st.write(item["chunk"])
                            st.divider()

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })