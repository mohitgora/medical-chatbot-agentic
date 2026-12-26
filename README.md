# 🧠 SochAI — Agentic Medical AI Assistant

An intelligent medical information assistant powered by Agentic AI, Retrieval-Augmented Generation (RAG), LangGraph, and Google Gemini.

SochAI combines medical document retrieval, intelligent web search, conversational memory, image understanding, and voice interaction into a unified AI-powered application.

---

## 🛠️ Technology Stack

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-Agentic_AI-green?style=for-the-badge)
![Gemini](https://img.shields.io/badge/Google-Gemini-blue?style=for-the-badge&logo=google)
![Pinecone](https://img.shields.io/badge/Pinecone-Vector_Database-black?style=for-the-badge)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite)

---

## 📌 Project Overview

SochAI is an agentic medical chatbot designed to provide context-aware medical information using a combination of:

- Large Language Models (LLMs)
- Retrieval-Augmented Generation (RAG)
- Conditional agent routing
- Vector similarity search
- Real-time web search
- Multimodal AI
- Persistent conversational state

Unlike traditional chatbots, SochAI uses a LangGraph-based workflow to determine whether retrieved medical knowledge is sufficient or additional web search is required.

---

## ✨ Key Features

| Feature | Description |
|---|---|
| Agentic AI | Intelligent conditional routing using LangGraph |
| Medical RAG | Retrieves relevant information from medical documents |
| Semantic Search | Vector similarity search using Pinecone |
| Web Search | Retrieves additional information through Tavily |
| Conversational Memory | SQLite-based LangGraph checkpointing |
| Image Understanding | Medical image description using Gemini Vision |
| Voice Input | Audio transcription using Google Gemini |
| Voice Output | Text-to-speech using Edge TTS |
| Source Attribution | Displays retrieved PDF pages and web sources |
| API Authentication | Bearer token-based API protection |
| Interactive UI | Responsive chatbot interface |

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[User Interface] --> B[FastAPI Backend]
    B --> C[LangGraph Agent]
    C --> D[Knowledge Retrieval]
    D --> E[Pinecone Vector Database]
    E --> F{Is additional information required?}
    F -->|Yes| G[Tavily Web Search]
    F -->|No| H[Gemini LLM]
    G --> H
    H --> I[Response Generation]
    I --> J[User Interface]
    C <--> K[SQLite Checkpointer]
```

---

## 🔄 Agentic AI Workflow

1. The user submits a medical question.
2. FastAPI receives and validates the request.
3. The LangGraph agent processes the conversation state.
4. The retrieval node searches the Pinecone knowledge base.
5. A conditional routing function evaluates retrieved information.
6. Tavily web search is triggered when additional information is required.
7. Google Gemini generates a context-aware response.
8. The response and available sources are returned to the user.

---

## 📚 RAG Pipeline

```mermaid
flowchart LR
    A[Medical PDF] --> B[Text Extraction]
    B --> C[Text Chunking]
    C --> D[Google Embeddings]
    D --> E[Pinecone Database]
    F[User Query] --> G[Query Embedding]
    G --> E
    E --> H[Relevant Context]
    H --> I[Gemini LLM]
    I --> J[Generated Answer]
```

### Document Ingestion

- Medical knowledge extracted from a 599-page PDF.
- Text chunking with overlapping context.
- Google Gemini embedding model.
- 1024-dimensional vector embeddings.
- Pinecone cosine similarity search.
- Batch processing and retry handling.
- Duplicate chunk detection for resumable ingestion.

---

## 💻 Technical Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | FastAPI |
| Agent Orchestration | LangGraph |
| LLM Integration | LangChain Google GenAI |
| Language Model | Google Gemini |
| Embedding Model | Gemini Embeddings |
| Vector Database | Pinecone |
| Web Search | Tavily |
| PDF Processing | PyMuPDF |
| Conversation Checkpointing | SQLite |
| Text-to-Speech | Edge TTS |
| Frontend | HTML, CSS, JavaScript |
| API Server | Uvicorn |
| Version Control | Git and GitHub |
| Planned Deployment | Render |

---

## 📂 Project Structure

```text
medical-chatbot-agentic/
│
├── app/
│   ├── __init__.py
│   ├── agent.py
│   ├── config.py
│   ├── knowledge.py
│   └── main.py
│
├── data/
│   └── medicine book.pdf
│
├── static/
│   ├── app.js
│   └── style.css
│
├── templates/
│   └── index.html
│
├── create_index.py
├── ingest.py
├── test_agent.py
├── requirements.txt
├── .gitignore
└── README.md
```

---

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/mohitgora/medical-chatbot-agentic.git
cd medical-chatbot-agentic
```

### 2. Create a Virtual Environment

```bash
python -m venv myenv
```

### 3. Activate the Virtual Environment

Windows PowerShell:

```powershell
.\myenv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source myenv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 🔑 Environment Variables

Create a `.env` file in the root directory.

```env
GOOGLE_API_KEY=your_google_api_key
PINECONE_API_KEY=your_pinecone_api_key
TAVILY_API_KEY=your_tavily_api_key

PINECONE_INDEX=medical-chatbot-v2

GOOGLE_CHAT_MODEL=gemini-3.5-flash-lite
GOOGLE_EMBED_MODEL=gemini-embedding-001
GOOGLE_VISION_MODEL=gemini-3.5-flash-lite

API_TOKEN=your_secure_api_token

ALLOWED_ORIGINS=http://localhost:8000,http://127.0.0.1:8000
```

Use Gemini model IDs supported by your Google API account.

Generate a secure API token:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Never commit your `.env` file or API credentials to GitHub.

---

## 🗄️ Pinecone Database Setup

Create a Pinecone vector index using the following configuration:

| Parameter | Value |
|---|---|
| Index Name | medical-chatbot-v2 |
| Dimensions | 1024 |
| Metric | Cosine |
| Vector Type | Dense |
| Cloud | AWS |
| Region | us-east-1 |

Run the index creation script:

```bash
python create_index.py
```

---

## 📥 Medical Knowledge Ingestion

Place a legally obtained medical PDF inside the `data` directory.

Run:

```bash
python ingest.py --pdf "data/medicine book.pdf"
```

The ingestion pipeline extracts text, generates embeddings, and stores vectors in Pinecone.

The PDF is not included in the public repository.

---

## 🧪 Test the AI Agent

```bash
python test_agent.py
```

The test script displays:

- Generated AI response
- Selected agent route
- Retrieved PDF sources
- Similarity scores
- Web search sources

---

## 🚀 Run the Application

Start the FastAPI server:

```bash
python -m uvicorn app.main:app --reload
```

Open the application:

```text
http://127.0.0.1:8000
```

Enter your configured API token in the chatbot interface.

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Chatbot interface |
| GET | `/api/health` | Application health check |
| POST | `/api/chat` | AI-powered medical conversation |
| POST | `/api/transcribe` | Audio transcription |
| POST | `/api/speak` | Text-to-speech generation |
| GET | `/docs` | Interactive API documentation |

FastAPI Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

---

## ☁️ Deployment

SochAI can be deployed as a Python web service on Render.

### Build Command

```bash
pip install -r requirements.txt
```

### Start Command

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Configure all required environment variables in the Render dashboard.

Since Pinecone is cloud-hosted, the existing vector index can be accessed without repeating document ingestion during deployment.

Deployment status: Pending verification.

---

## 🔐 Security Considerations

- Environment-based API credential management.
- Bearer token authentication.
- Request validation using Pydantic.
- Configurable CORS policy.
- Image and audio upload validation.
- Medical safety instructions in the LLM prompt.

Additional security, privacy, and clinical safety testing is required before production use.

---

## 🎯 Engineering Concepts Demonstrated

This project demonstrates practical implementation of:

- Generative AI
- Agentic AI systems
- Retrieval-Augmented Generation
- LangGraph state management
- Conditional graph routing
- Vector databases
- Semantic search
- Prompt engineering
- LLM tool integration
- Multimodal AI
- Conversational checkpointing
- REST API development
- Full-stack AI application development

---

## 🛣️ Future Roadmap

- [ ] Advanced hybrid retrieval
- [ ] Cross-encoder reranking
- [ ] LLM evaluation using RAGAS
- [ ] LangSmith observability and tracing
- [ ] Token streaming
- [ ] PostgreSQL-based conversation persistence
- [ ] Redis caching and rate limiting
- [ ] JWT-based user authentication
- [ ] Docker containerization
- [ ] Automated testing with Pytest
- [ ] GitHub Actions CI/CD pipeline
- [ ] Production monitoring
- [ ] Medical response safety evaluation
- [ ] Improved frontend experience

---

## ⚠️ Medical Disclaimer

SochAI is an educational AI engineering project.

It is not a licensed medical professional or a clinically validated medical device.

Generated responses may be inaccurate, incomplete, or outdated. The application must not be used as a substitute for professional medical advice, diagnosis, or treatment.

Do not upload confidential patient records or sensitive personal health information.

---

## 👨‍💻 Author

**Mohit Gora**

B.Tech — Software Engineering  
Delhi Technological University (DTU)

Aspiring AI Engineer | Generative AI | Agentic AI | RAG Systems

GitHub: [mohitgora](https://github.com/mohitgora)

---

## ⭐ Support

If you find this project useful, consider giving the repository a star.

---

<p align="center">
  <b>SochAI — Exploring Intelligent Healthcare Assistance through Agentic AI</b>
</p>

<p align="center">
  Built with Python, LangGraph, Gemini, Pinecone and FastAPI.
</p>