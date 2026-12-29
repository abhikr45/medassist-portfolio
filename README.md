<div align="center">
  <img src="app/static/assistant.svg" alt="" width="120">
  <h1>MedAssist</h1>
  <p>A health information chatbot that searches local documents before it answers.</p>
  <p><a href="https://medassist-hfle.onrender.com/"><strong>Try the live app ↗</strong></a> · <a href="#run-locally">Run locally</a> · <a href="#mobile-preview">Mobile preview</a> · <a href="#tests">Tests</a></p>
</div>

![MedAssist desktop home screen with a question box and four suggested topics](docs/screenshots/desktop.png)

## What I built

MedAssist pairs a responsive Flask chat interface with a retrieval-augmented generation (RAG) pipeline. Users can start with an editable suggestion or type their own question. The app searches a local FAISS index, then asks a language model on Groq to answer from the retrieved passages.

**The deployment challenge** was fitting document search into a 512 MiB Render instance. After the original worker ran out of memory, I switched the embedding model to quantized MiniLM on ONNX Runtime, limited inference threads and deferred model loading until the first question. The homepage can now render before the model loads. The first answer can take longer.

> **Scope** — This is an educational software project. AI answers may be wrong. Do not use it for diagnosis, treatment decisions or emergencies. Keep personal and patient information out of the demo.

## How it works

```mermaid
flowchart LR
    A[PDFs or sample text] --> B[Text chunks]
    B --> C[MiniLM on ONNX]
    C --> D[(FAISS)]
    E[Question] --> F[Flask]
    F -->|Embed and search| D
    D -->|Top 4 passages| G[LangChain prompt]
    F -->|Question| G
    G --> H[Groq]
    H --> I[Chat response]
    I --> J[(SQLite)]
```

| Component | Design choice |
| --- | --- |
| [Document ingestion](app/components/pdf_load.py) | Split text into chunks of up to 500 characters with 50 characters of overlap to preserve context across boundaries. |
| [Embeddings](app/components/embeddings.py) | Run a pinned, quantized version of [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) locally. Apply mean pooling and normalize each vector. |
| [Retrieval](app/components/retriever.py) | Retrieve up to four passages per question. Ask GPT-OSS 20B via Groq to flag insufficient context. |
| [Chat history](app/components/history.py) | Store messages in SQLite under a random browser session ID. Previous messages are displayed, but each search uses only the current question. |

## Mobile preview

<p align="center">
  <img src="docs/screenshots/mobile.png" width="39%" alt="Mobile home screen with editable topic suggestions">
  &nbsp;&nbsp;
  <img src="docs/screenshots/conversation.png" width="39%" alt="Example chat about the fictional clinic library and reading group">
</p>

The conversation screenshot uses scripted replies from the [fictional clinic sample](docs/demo.txt). The public repository excludes the live app’s document collection, generated indexes and chat history.

## Run locally

Use Python 3.12 on x86-64 with AVX2 support. The first index build downloads the tokenizer and ONNX model from Hugging Face.

```bash
git clone https://github.com/abhikr45/medassist-portfolio.git
cd medassist-portfolio
python -m venv .venv
```

Activate the environment with `.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` on macOS/Linux.

### 1. Try retrieval without an API key

```bash
python -m pip install -r requirements.txt
python -m app.components.dataloader --demo --check "Where is the clinic library?"
```

The first match should mention the **second floor beside the elevators**. This tests indexing and search without sending the question to Groq.

### 2. Start chat

Copy [`.env.example`](.env.example) to `.env`. Set `GROQ_API_KEY` using a [Groq API key](https://console.groq.com/keys). Set `SECRET_KEY` to a random value generated with `python -c "import secrets; print(secrets.token_hex(32))"` to keep sessions valid across restarts.

```bash
python -m app.application
```

Open [localhost:5000](http://127.0.0.1:5000/) and ask **“When does the reading group meet?”** The demo index covers only the fictional clinic.

### 3. Use your own documents

Create a `data/` folder in the project root. Add text-based PDFs you have permission to process and share with the model provider. Stop the app, run the following command, then restart it.

```bash
python -m app.components.dataloader
```

Each build replaces the previous index. Scanned images require OCR first. Only load indexes you generated yourself because the FAISS document store uses Python pickle.

## Tests

```bash
python -m unittest discover -s tests -v
```

The [Flask tests](tests/test_chat.py) use a temporary database and a simulated model. They check session isolation, chat clearing, escaping, empty input and draft recovery after a failed request.

## Data handling and limitations

- The browser sends the question to Flask. Groq receives the question and retrieved excerpts. Local embedding does not make chat fully offline.
- SQLite stores messages in plaintext. **New chat** clears the current session’s messages. Closing the browser alone does not delete stored rows.
- Retrieval can miss relevant passages, and generated answers have no inline citations. This prototype has no clinical validation or user authentication.

Built by [Abhishek Kumar](https://github.com/abhikr45) · [Plus Jakarta Sans font license](app/static/font-license.txt)
