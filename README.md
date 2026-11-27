A small program that finds the notes that best match your question. It uses plain Python, with nothing extra to install.

It is the **retrieval** part of **RAG** (Retrieval-Augmented Generation): first find useful information, then give it to an AI model to answer with. This project builds the prompt but does not call an AI model yet.

## How to run

```bash
python ask_my_notes.py
```

Type a question and press Enter. Type `quit` to exit.

## Example

```text
Ask a question (or 'quit'): What is cosine similarity?
[0.53] Cosine similarity measures the angle between two vectors.

--- Prompt for an LLM ---
Answer using only this context. If the answer is not there, say you don't know.

Context:
- Cosine similarity measures the angle between two vectors.

Question: What is cosine similarity?
```

`0.53` is the match score. Higher means a closer match.

## How it works

```text
Question -> split into words -> turn into numbers -> compare with notes -> best matches -> prompt
```

| Step | Function | What it does |
|---|---|---|
| 1 | `tokenize` | Makes text lowercase, splits it into words, and removes common words like "the" and "is" |
| 2 | `compute_idf` | Gives rare words a higher weight, because they tell notes apart better |
| 3 | `vectorize` | Turns text into numbers: word count x word weight |
| 4 | `cosine` | Compares two sets of numbers. 0 means no shared words, 1 means same direction |
| 5 | `search` | Scores every note and returns up to 2 with a score above 0 |
| 6 | `build_prompt` | Puts the matching notes and your question into a prompt |

### A small example of step 1

```text
"What is cosine similarity?"  ->  ["cosine", "similarity"]
```

## Words to know

| Word | Meaning |
|---|---|
| Token | A small piece of text, here a single word |
| Vector | A set of numbers that represents text |
| TF | Term frequency: how often a word appears in a text |
| IDF | Inverse document frequency: how rare a word is across all notes |
| LLM | Large language model, the kind of AI that writes answers |
| Prompt | The instructions and information sent to an LLM |

## Add your own notes

Edit the `NOTES` list at the top of `ask_my_notes.py`:

```python
NOTES = [
    "Git saves versions of your code.",
    "GitHub stores Git repositories online.",
]
```

## Limitations

- It matches exact words only, so "car" does not match "automobile".
- "model" and "models" count as different words.
- It only reads English letters, so numbers are ignored.
- Notes are written inside the code.

## Next steps

- [ ] Search by meaning using embeddings
- [ ] Read notes from files
- [ ] Connect an LLM to write answers
- [ ] Add a simple web page
