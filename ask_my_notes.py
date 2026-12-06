"""Ask My Notes: the retrieval part of RAG, in plain Python (no installs)."""
import math
import re
from collections import Counter
from pathlib import Path

NOTES_PATH = Path(__file__).parent / "notes.txt"

NOTES = [
    "Python lists are ordered and mutable. Tuples are ordered and immutable.",
    "An embedding turns text into a vector of numbers so we can compare meaning.",
    "Cosine similarity measures the angle between two vectors.",
    "RAG retrieves relevant documents and gives them to a language model as context.",
    "An API lets one program send requests to another program and get responses.",
    "Overfitting means a model memorizes training data and fails on new data.",
]

STOPWORDS = {"a", "an", "the", "is", "are", "and", "to", "of", "on", "in",
             "it", "so", "we", "as", "what", "how", "does", "do"}
MIN_SCORE = 0.15  # notes scoring below this are treated as irrelevant
MAX_QUESTION_LENGTH = 200


# Step 1: split text into clean words (tokens)
def load_notes(path=NOTES_PATH):
    try:
        with open(path, encoding="utf-8") as file:
            notes = [line.strip() for line in file if line.strip()]
    except FileNotFoundError:
        return NOTES
    return notes or NOTES


# Step 1: split text into clean words (tokens)
def normalize(word):
    # Simple plural handling: "tuples" -> "tuple", but keep "class" and "analysis"
    if len(word) > 3 and word.endswith("s") and not word.endswith(("ss", "is", "us")):
        return word[:-1]
    return word


def tokenize(text):
    words = re.findall(r"[a-z]+", text.lower())
    return [normalize(w) for w in words if w not in STOPWORDS]

# Step 2: rare words get a higher weight (IDF)
def compute_idf(docs):
    counts = Counter(word for doc in docs for word in set(tokenize(doc)))
    return {w: math.log(len(docs) / c) + 1 for w, c in counts.items()}


# Step 3: turn text into a vector {word: weight}
def vectorize(text, idf):
    tf = Counter(tokenize(text))
    return {w: n * idf[w] for w, n in tf.items() if w in idf}


# Step 4: compare two vectors (1 = same direction, 0 = nothing shared)
def cosine(a, b):
    dot = sum(a[w] * b[w] for w in a if w in b)
    length_a = math.sqrt(sum(v * v for v in a.values()))
    length_b = math.sqrt(sum(v * v for v in b.values()))
    if length_a == 0 or length_b == 0:
        return 0.0
    return dot / (length_a * length_b)


# Step 5: find the best matching notes
def build_index(docs):
    idf = compute_idf(docs)
    return idf, [(d, vectorize(d, idf)) for d in docs]


def search(question, index, top_k=2):
    idf, entries = index
    q = vectorize(question, idf)
    scored = [(cosine(q, vector), d) for d, vector in entries]
    scored.sort(key=lambda item: item[0], reverse=True)
    return [(score, doc) for score, doc in scored[:top_k] if score >= MIN_SCORE]

# Step 6: build the prompt you would send to an LLM
def matched_words(question, doc):
    return sorted(set(tokenize(question)) & set(tokenize(doc)))


# Step 6: build the prompt you would send to an LLM
def build_prompt(question, results):
    context = "\n".join(f"- {doc}" for _, doc in results)
    return ("Answer using only this context. If the answer is not there, "
            f"say you don't know.\n\nContext:\n{context}\n\nQuestion: {question}")

def validate_question(question):
    """Return an error message, or None if the question is valid."""
    if len(question) > MAX_QUESTION_LENGTH:
        return f"Question is too long (max {MAX_QUESTION_LENGTH} characters)."
    if not tokenize(question):
        return "Please ask a question with at least one meaningful word."
    return None
if __name__ == "__main__":
    index = build_index(load_notes())
    while True:
        try:
            question = input("\nAsk a question (or 'quit'): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break
        if question.lower() in ("quit", "exit"):
            break
        error = validate_question(question)
        if error:
            print(error)
            continue
        results = search(question, index)
        if not results:
            print("No matching note found.")
            continue
        for score, doc in results:
            print(f"[{score:.2f}] {doc}")
            print(f"       matched: {', '.join(matched_words(question, doc))}")
        print("\n--- Prompt for an LLM ---")
        print(build_prompt(question, results))
