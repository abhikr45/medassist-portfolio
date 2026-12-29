import os

from dotenv import load_dotenv
from flask import Flask, redirect, render_template, request, session, url_for
from markupsafe import Markup, escape

from app.components.history import clear_history, create_table, get_history, save_chat

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY") or os.urandom(24)
create_table()
_qa_chain = None


def get_qa_chain():
    global _qa_chain
    if _qa_chain is None:
        from app.components.retriever import create_qa_chain

        _qa_chain = create_qa_chain()
    return _qa_chain


@app.template_filter("br_tag")
def br_tag(value):
    return escape(value).replace("\n", Markup("<br>\n"))


@app.route("/", methods=["GET", "POST"])
def index():
    if "chat_id" not in session:
        session["chat_id"] = os.urandom(24).hex()
    chat_id = session["chat_id"]
    draft = ""
    if request.method == "POST":
        question = request.form.get("prompt", "").strip()
        if not question:
            return redirect(url_for("index"))
        try:
            response = get_qa_chain().invoke({"query": question})
            answer = (response.get("result") or "").strip()
            if not answer:
                raise ValueError("Empty model response")
            save_chat(chat_id, question, answer)
        except Exception as exc:
            app.logger.warning("Chat request failed (%s)", type(exc).__name__)
            draft = question
        else:
            return redirect(url_for("index"))

    messages = []
    for question, answer, _ in get_history(chat_id):
        messages.extend([
            {"role": "user", "content": question},
            {"role": "bot", "content": answer},
        ])
    return render_template("index.html", messages=messages, error=bool(draft), draft=draft)


@app.route("/clear")
def clear():
    if "chat_id" in session:
        clear_history(session["chat_id"])
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")))
