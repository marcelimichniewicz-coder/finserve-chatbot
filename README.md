# FinServe Client Support Chatbot — Proof of Concept

An AI-powered support chatbot for FinServe, a fictional financial services company.
Built as a proof-of-concept using a RAG (Retrieval-Augmented Generation) architecture.

## What it does

- Answers common client questions about FinServe's loan products, application process, repayment, KYC, and more
- Retrieves relevant policy entries from a structured knowledge base before generating each answer
- Automatically escalates complex or sensitive queries to a human agent
- Maintains conversation history for multi-turn interactions

## Architecture

```
User question
     │
     ▼
Escalation check ──► (if urgent/sensitive) ──► Human agent flag
     │
     ▼
Knowledge retrieval (keyword matching against knowledge base)
     │
     ▼
Prompt construction (question + retrieved context)
     │
     ▼
Claude API (answer generation, grounded in retrieved context)
     │
     ▼
Response + escalation signal
```

## How to run

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/finserve-chatbot.git
cd finserve-chatbot
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set your Anthropic API key

```bash
export ANTHROPIC_API_KEY=your_api_key_here
```

### 4. Run the app

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

## Files

| File | Purpose |
|------|---------|
| `knowledge_base.py` | Structured FinServe FAQ and policy data |
| `chatbot.py` | RAG logic, Claude API calls, escalation detection |
| `app.py` | Streamlit web interface |
| `requirements.txt` | Python dependencies |

## Extensions (given more time)

- Replace keyword retrieval with vector embeddings (e.g. `sentence-transformers` + `pgvector`)
- Connect to a real CRM to fetch live client data (application status, account details)
- Add ticket logging — every conversation saved to a database with escalation flag
- Agent dashboard — human agents see escalated conversations with full context summary
- Multilingual support
