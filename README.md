# AI Engineering Study Assistant

A small RAG app that helps you learn the basics of AI engineering: LLMs, prompting, retrieval-augmented generation (RAG), agents, voice AI, evaluation, and deployment. Ask questions in plain English, get quizzed, and look up terms. Every answer comes from the notes in the `docs` folder, with sources shown.

## Why I built it

The best way to understand RAG is to build it. This project is both a working RAG system and a study guide for the field it belongs to. It is useful if you are starting out in AI engineering, or if you want a small, readable example of how a RAG app is put together, including how to measure whether it works.

## Features

- **Ask:** chat with the notes. Answers cite their sources, like [1] and [2]. A follow-up question such as "and how do I test it?" is rewritten into a standalone question before searching.
- **Quiz me:** picks a random note, asks a question, and grades your answer against the note.
- **Glossary:** quick lookup of 25 key terms.
- **Evaluation script:** measures how often search finds the right section (`python evaluate.py`).
- **Works with or without an API key.** Without a key it shows the most relevant notes. With a key it writes a short, sourced answer.

## How it works

1. The notes in `docs/` are split by headings into sections (chunks).
2. **Keyword search** (TF-IDF with short letter patterns) scores every chunk against the question.
3. If `fastembed` is installed, **meaning search** (embeddings with a small free model) scores them too. The two rankings are merged with reciprocal rank fusion, a standard hybrid search method.
4. The top chunks go to an LLM (Gemini) with strict instructions: answer only from these notes, cite them, and say so if the answer is not there.
5. The sources are listed under the answer so you can check them.

## Run it

```
pip install -r requirements.txt
python app.py
```

Open the address shown in the terminal.

To turn on written answers, get a free key from Google AI Studio and set it before running:

- Windows: `set GEMINI_API_KEY=your-key`
- Mac/Linux: `export GEMINI_API_KEY=your-key`

Never commit your key to GitHub. If the model name stops working, set `GEMINI_MODEL` to a current name from AI Studio.

The first run with `fastembed` downloads a small embedding model (about 100 to 150 MB). To skip it, set `USE_EMBEDDINGS=0`, or remove `fastembed` from `requirements.txt`.

## Evaluation

`python evaluate.py` runs 32 test questions (in `tests/eval_questions.json`) and checks whether the right section appears in the top results.

| Method | hit@1 | hit@3 | MRR |
|---|---|---|---|
| Keyword only | 0.81 | 0.91 | 0.87 |
| Hybrid (keyword + meaning) | run `evaluate.py` and add your number here | | |

Be careful with these numbers: the test questions were written from the same notes, so they are friendlier than real user questions. Add your own harder questions and see what breaks.

## Project structure

```
app.py                 the web app (Gradio)
rag_core.py            loading, search, prompts, quiz and glossary logic
evaluate.py            search evaluation
docs/                  the notes (add your own .md files)
tests/eval_questions.json
requirements.txt
```

## Add your own notes

Put any `.md` file in `docs/`. Use `## Heading` for each section and keep each section to one idea. Restart the app.

## Limitations

- The notes are a short introduction written for learning. They are not complete or an authority. Check important details against official documentation.
- Keyword search misses questions worded very differently from the notes. Meaning search helps but is not perfect.
- The quiz grading is done by an LLM and can be wrong. It is a study aid, not an exam.
- It is a demo, not a production system. It has no user accounts, logging, or rate limiting.

## Ideas for next steps

- Add a reranking step.
- Support PDF upload.
- Add a "needs a human" confidence check.
- Grow the test set and track results over time.
- Deploy a public demo (for example on Hugging Face Spaces).
