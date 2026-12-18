"""AI Engineering Study Assistant - run with:  python app.py"""
import gradio as gr

from rag_core import (Retriever, answer_question, grade_answer, load_chunks,
                      load_glossary, llm_available, make_quiz_question, random_chunk)

CHUNKS = load_chunks()
RETRIEVER = Retriever(CHUNKS)
GLOSSARY = load_glossary()

EXAMPLES = [
    "What is RAG and why do people use it?",
    "How can I reduce hallucinations?",
    "Why is latency such a problem in voice agents?",
    "What is the difference between keyword and semantic search?",
    "Where should I keep my API keys?",
]


def history_to_text(history, max_turns=6):
    """Gradio sends history in different shapes depending on the version. Handle both."""
    lines = []
    for item in (history or [])[-max_turns:]:
        if isinstance(item, dict):
            lines.append("%s: %s" % (item.get("role", "user"), item.get("content", "")))
        elif isinstance(item, (list, tuple)) and len(item) == 2:
            lines.append("user: %s" % item[0])
            if item[1]:
                lines.append("assistant: %s" % item[1])
    return "\n".join(lines)


def chat_fn(message, history):
    return answer_question(RETRIEVER, message, history_to_text(history))


def new_question():
    chunk = random_chunk(RETRIEVER)
    return make_quiz_question(chunk), chunk.id, "", ""


def check_answer(learner_answer, chunk_id, question):
    if chunk_id is None:
        return "Press 'New question' first."
    return grade_answer(CHUNKS[int(chunk_id)], question, learner_answer)


def lookup(term):
    term = (term or "").strip().lower()
    rows = [(t, d) for t, d in GLOSSARY if not term or term in t.lower() or term in d.lower()]
    if not rows:
        return "No matching term. Try a shorter word."
    return "\n\n".join("**%s**: %s" % (t, d) for t, d in rows)


with gr.Blocks(title="AI Engineering Study Assistant") as demo:
    gr.Markdown(
        "# AI Engineering Study Assistant\n"
        "Learn LLMs, prompting, RAG, agents and voice AI. Ask questions, get quizzed, look up terms. "
        "Answers come only from the notes in the `docs` folder, with sources shown."
    )
    with gr.Tab("Ask"):
        gr.ChatInterface(fn=chat_fn, examples=EXAMPLES)
    with gr.Tab("Quiz me"):
        question_box = gr.Textbox(label="Question", interactive=False, lines=2)
        chunk_state = gr.State(None)
        answer_box = gr.Textbox(label="Your answer", lines=4)
        with gr.Row():
            new_btn = gr.Button("New question")
            check_btn = gr.Button("Check my answer", variant="primary")
        feedback = gr.Markdown()
        new_btn.click(new_question, outputs=[question_box, chunk_state, answer_box, feedback])
        check_btn.click(check_answer, inputs=[answer_box, chunk_state, question_box], outputs=feedback)
    with gr.Tab("Glossary"):
        term_box = gr.Textbox(label="Search a term (leave empty to see all)")
        result = gr.Markdown(lookup(""))
        term_box.change(lookup, inputs=term_box, outputs=result)
    with gr.Tab("About"):
        gr.Markdown(
            "- Notes loaded: **%d** sections\n"
            "- Search mode: **%s**\n"
            "- AI answers: **%s**" % (
                len(CHUNKS), RETRIEVER.mode,
                "on (API key found)" if llm_available() else "off (no API key, showing notes instead)")
        )

if __name__ == "__main__":
    demo.launch()
