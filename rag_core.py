"""
Core logic for the AI Engineering Study Assistant.

Pieces:
  1. load_chunks   - read the notes and cut them into sections
  2. Retriever     - keyword search (TF-IDF) + optional meaning search (embeddings)
  3. answer_question - retrieve, build a prompt, ask the LLM, show sources
  4. quiz helpers  - make a question from a note, grade the learner's answer
  5. glossary      - small term lookup
Everything works without an API key (it falls back to showing the notes).
"""
import glob
import os
import random
import re
from dataclasses import dataclass

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ---- Settings (can be changed with environment variables) -----------------
DOCS_FOLDER = os.environ.get("DOCS_FOLDER", "docs")
MODEL_NAME = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")  # check AI Studio if it stops working
EMBED_MODEL = "BAAI/bge-small-en-v1.5"                           # small, free, runs on a normal laptop
TOP_K = 4                 # how many notes to give the AI
MIN_LEXICAL_SCORE = 0.08  # keyword-only mode: ignore notes that match too weakly
MAX_CHUNK_CHARS = 1200    # split very long sections
# ----------------------------------------------------------------------------


@dataclass
class Chunk:
    id: int
    source: str   # file name
    title: str    # section heading
    text: str


# ============================ 1. Loading notes ==============================
def split_long(text, limit=MAX_CHUNK_CHARS):
    """Split a long section at paragraph breaks so no piece is too big."""
    if len(text) <= limit:
        return [text]
    parts, current = [], ""
    for para in text.split("\n\n"):
        if current and len(current) + len(para) > limit:
            parts.append(current.strip())
            current = ""
        current += para + "\n\n"
    if current.strip():
        parts.append(current.strip())
    return parts


def load_chunks(folder=DOCS_FOLDER):
    """Read every .md file (except the glossary) and split it by '## ' headings."""
    chunks = []
    for path in sorted(glob.glob(os.path.join(folder, "*.md"))):
        name = os.path.basename(path)
        if name.lower() == "glossary.md":
            continue
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        for section in re.split(r"(?m)^## ", text)[1:]:
            title, _, body = section.partition("\n")
            body = body.strip()
            if not body:
                continue
            for piece in split_long(body):
                chunks.append(Chunk(len(chunks), name, title.strip(), piece))
    return chunks


def load_glossary(folder=DOCS_FOLDER):
    """Read lines like: - **Term**: definition"""
    path = os.path.join(folder, "glossary.md")
    items = []
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                m = re.match(r"-\s+\*\*(.+?)\*\*:\s*(.+)", line.strip())
                if m:
                    items.append((m.group(1), m.group(2)))
    return items


# ============================ 2. Searching ==================================
class Retriever:
    """Keyword search always; meaning search too if 'fastembed' is installed."""

    def __init__(self, chunks, use_embeddings=None):
        self.chunks = chunks
        self.texts = ["%s. %s" % (c.title, c.text) for c in chunks]
        # Short letter patterns let "park" match "parking", "cancel" match "cancelling"
        self.tfidf = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
        self.tfidf_matrix = self.tfidf.fit_transform(self.texts)
        self.embedder = None
        self.emb_matrix = None
        if use_embeddings is None:
            use_embeddings = os.environ.get("USE_EMBEDDINGS", "1") != "0"
        if use_embeddings:
            self._load_embedder()

    def _load_embedder(self):
        try:
            from fastembed import TextEmbedding
            embedder = TextEmbedding(EMBED_MODEL)
            vecs = np.array(list(embedder.embed(self.texts)))
            self.emb_matrix = vecs / np.linalg.norm(vecs, axis=1, keepdims=True)
            self.embedder = embedder
        except Exception as e:  # not installed, no internet, etc.
            print("Meaning search not available, using keyword search only (%s)" % e)
            self.embedder = None
            self.emb_matrix = None

    @property
    def mode(self):
        return "hybrid (keyword + meaning)" if self.embedder is not None else "keyword only"

    def search(self, query, k=TOP_K):
        """Return a list of (chunk, score), best first."""
        q = self.tfidf.transform([query])
        lex = cosine_similarity(q, self.tfidf_matrix).flatten()
        lex_rank = np.argsort(-lex)

        if self.embedder is None:
            return [(self.chunks[i], float(lex[i])) for i in lex_rank[:k] if lex[i] >= MIN_LEXICAL_SCORE]

        qv = np.array(list(self.embedder.embed([query])))[0]
        qv = qv / np.linalg.norm(qv)
        sem = self.emb_matrix @ qv
        sem_rank = np.argsort(-sem)

        # Reciprocal rank fusion: merge two rankings without worrying about score scales
        fused = {}
        for ranking in (lex_rank, sem_rank):
            for pos, i in enumerate(ranking[:20]):
                fused[int(i)] = fused.get(int(i), 0.0) + 1.0 / (60 + pos + 1)
        best = sorted(fused, key=fused.get, reverse=True)[:k]
        return [(self.chunks[i], fused[i]) for i in best]


# ============================ 3. Talking to the LLM =========================
def llm_available():
    return bool(os.environ.get("GEMINI_API_KEY"))


def generate(prompt, temperature=0.2):
    from google import genai
    from google.genai import types
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=temperature),
    )
    return response.text


def rewrite_query(question, history_text):
    """Turn a follow-up like 'and the second one?' into a question that stands alone."""
    prompt = (
        "Here is a conversation, then a new question. Rewrite the new question so it "
        "makes sense on its own, using the conversation for context. "
        "Return ONLY the rewritten question.\n\n"
        "CONVERSATION:\n%s\n\nNEW QUESTION: %s" % (history_text, question)
    )
    try:
        return generate(prompt, temperature=0).strip() or question
    except Exception:
        return question


def format_sources(hits):
    return "\n".join("[%d] %s > %s" % (n, c.source, c.title) for n, (c, _) in enumerate(hits, 1))


def answer_question(retriever, question, history_text=""):
    """Main RAG function. Returns the answer text (with sources)."""
    search_text = question
    if history_text and llm_available():
        search_text = rewrite_query(question, history_text)

    hits = retriever.search(search_text)
    if not hits:
        return ("I could not find anything about that in my notes. "
                "Try rephrasing, or ask about LLMs, prompting, RAG, agents, voice AI or deployment.")

    if not llm_available():
        parts = ["(No API key set, so here are the most relevant notes:)"]
        for n, (c, _) in enumerate(hits, 1):
            parts.append("**[%d] %s**\n%s" % (n, c.title, c.text))
        return "\n\n".join(parts)

    notes = "\n\n".join("[%d] %s\n%s" % (n, c.title, c.text) for n, (c, _) in enumerate(hits, 1))
    prompt = (
        "You are a patient tutor who explains AI engineering in plain English.\n"
        "Answer the question using ONLY the numbered notes below.\n"
        "Cite the notes you used like [1] or [2].\n"
        "If the notes do not contain the answer, say so clearly instead of guessing.\n"
        "Keep the answer short and simple.\n\n"
        "NOTES:\n%s\n\nQUESTION: %s" % (notes, search_text)
    )
    try:
        reply = generate(prompt)
    except Exception as e:
        parts = ["The AI step failed (%s). Here are the notes I found:" % e]
        for n, (c, _) in enumerate(hits, 1):
            parts.append("**[%d] %s**\n%s" % (n, c.title, c.text))
        return "\n\n".join(parts)
    return "%s\n\n**Sources**\n%s" % (reply, format_sources(hits))


# ============================ 4. Quiz helpers ===============================
def make_quiz_question(chunk):
    if llm_available():
        prompt = ("Write ONE short question that tests whether a learner understood this note. "
                  "Return only the question.\n\nNOTE:\n%s" % chunk.text)
        try:
            return generate(prompt, temperature=0.5).strip()
        except Exception:
            pass
    return "In your own words, explain: %s" % chunk.title


def grade_answer(chunk, question, learner_answer):
    if not learner_answer.strip():
        return "Write an answer first, then press Check."
    if llm_available():
        prompt = (
            "You are a friendly tutor. Using ONLY the note, grade the learner's answer.\n"
            "Reply in this format:\nScore: X/3\nWhat was right: ...\nWhat was missing: ...\n\n"
            "NOTE:\n%s\n\nQUESTION: %s\n\nLEARNER ANSWER: %s" % (chunk.text, question, learner_answer)
        )
        try:
            return generate(prompt, temperature=0.2)
        except Exception:
            pass
    return "(No AI grading available. Compare your answer with the note.)\n\n**%s**\n%s" % (chunk.title, chunk.text)


def random_chunk(retriever):
    return random.choice(retriever.chunks)
