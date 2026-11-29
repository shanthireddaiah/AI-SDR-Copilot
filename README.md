# AI SDR Copilot – Enterprise AI Company Research & Document Intelligence 🚀

A commercial-grade, enterprise-level AI Company Research and Document Intelligence application built with **Python, Django 5, Django REST Framework, React.js 18, Bootstrap 5, MySQL 8.0, ChromaDB, LangChain, LangGraph, and OpenAI**.

Designed to mirror the professional design quality, simplicity, usability, and speed of **Google Workspace, Microsoft 365, and Microsoft Copilot**.

---

## 🏛️ System Architecture

```
React.js 18 Enterprise Frontend (Bootstrap 5, Router, Axios)
                          │
                          ▼
            Django REST Framework APIs (/api/*)
                          │
                          ▼
             Django 5.2 Enterprise Backend
       ┌──────────────────┼──────────────────┐
       ▼                  ▼                  ▼
MySQL 8.0 Database  Document Ingestion  LangGraph Workflow Engine
(Users, Profiles,   (PyMuPDF, docx,     (StateGraph Orchestration)
 Companies, RAG,     openpyxl, CSV, TXT)     │
 Chat, Reports)           │                  ▼
                          ▼             ChromaDB Vector DB
                    OpenAI API          (User-Isolated Collections)
                    (gpt-4o-mini &           │
                     Embeddings) ────────────┘
                          │
                          ▼
              AI Intelligence with Verified
                Source Page Citations
                          │
                          ▼
               React Frontend / PDF Export
```

---

## 🚀 Key Modules & Capabilities

### 1. Executive Command Center (Dashboard)
- Real MySQL telemetry metrics: total documents, indexed status, researched companies, active chat sessions, stored vector chunks.
- Live activity audit feed tracking indexing events and outreach generation.
- One-click quick actions to upload documents, launch research, or generate outreach.

### 2. Multi-Format Document Management & RAG Indexing
- Supports **PDF** (via PyMuPDF / fitz), **Word** (.docx via python-docx), **Excel** (.xlsx via openpyxl), **CSV**, and **Plain Text** (.txt).
- Preserves exact page numbers, spreadsheet sheet names, and table row indices.
- Automatic chunking via LangChain `RecursiveCharacterTextSplitter`.
- Stores embeddings in user-isolated ChromaDB collections (`user_{user_id}_docs`), strictly enforcing multi-tenant privacy.
- Re-indexing and safe vector purging on document deletion.

### 3. AI Research Copilot Chat (Microsoft Copilot Aesthetic)
- Conversational interface inspired by Microsoft Copilot and ChatGPT.
- RAG pipeline grounding: every fact is retrieved from ChromaDB before response synthesis.
- Truthfulness enforcement: clearly states if information is missing rather than hallucinating answers.
- Interactive **Verified Source Citations**: document name, page number, and snippet drawer inspector.
- Copy-to-clipboard and session thread management.

### 4. Company Research (8 Enterprise Dimensions)
Enter a company name and website URL to synthesize:
1. Executive Business Overview
2. Products, Platforms & Services
3. Industry Category & Market Tier
4. Business Model & Revenue Mechanics
5. Target Customers & Buyer Personas
6. Competitor Landscape & Market Peers
7. Business Challenges & Operational Friction Points
8. Potential Sales Opportunities & Discovery Call Insights
- Verifiable source attribution: indicates live web data, user inputs, and internal RAG documents consulted.

### 5. Research Reports & Document Summaries
- Generate structured company dossiers or multi-page document intelligence summaries.
- Export and download corporate-styled PDF reports using **ReportLab** with custom styling, tables, and citations.

### 6. AI Sales Outreach Generator
- Generates 6 high-converting sales formats:
  - Cold Email (First-Contact)
  - Follow-up Sequence Email
  - Executive Value Proposition Memo
  - LinkedIn Connection & InMail
  - Phone Cold Call Pitch
  - Executive Meeting Request
- Selectable tone: Professional & Consultative, Bold & Direct, Friendly, or Technical.
- Live inline editor allowing sales reps to review and modify copy before saving or exporting to PDF/TXT.

---

## 🛠️ Technology Stack

| Layer | Technologies Used |
|---|---|
| **Backend** | Python 3.10+, Django 5.2, Django REST Framework, Gunicorn, Whitenoise |
| **Frontend** | React 18, JavaScript, HTML5, CSS3, Bootstrap 5, React Router, Axios, Bootstrap Icons |
| **Database** | MySQL 8.0 (via PyMySQL) |
| **Vector Store** | ChromaDB (PersistentClient with user-isolated collections) |
| **AI / RAG** | LangChain, LangGraph StateGraph, OpenAI (`gpt-4o-mini`, `text-embedding-3-small`) |
| **Document Processing** | PyMuPDF (PDF), python-docx (Word), openpyxl (Excel), csv engine |
| **Reporting Engine** | ReportLab 5.1 (Corporate PDF generation) |

---

## 📁 Project Structure

```text
AI-SDR/
├── backend/                  # Django 5.2 & Django REST Framework application
│   ├── accounts/             # Authentication, registration & user profiles
│   ├── chat/                 # LangGraph StateGraph AI Copilot
│   ├── dashboard/            # Telemetry & executive metrics
│   ├── outreach/             # 6-format SDR outreach generator
│   ├── rag/                  # Multi-format RAG ingestion (PyMuPDF, docx, openpyxl)
│   ├── research/             # 8-dimension company intelligence & ReportLab PDFs
│   ├── sdr_copilot/          # Project configuration, settings, URLs
│   ├── settings/             # User settings & API key management
│   ├── templates/            # Django fallback templates
│   ├── static/               # Classic static assets
│   ├── manage.py             # Django management CLI
│   ├── requirements.txt      # Python dependencies
│   ├── init_db.py            # MySQL database initialization script
│   ├── init_admin.py         # Admin user seeding script
│   └── test_enterprise_e2e.py# 12-suite automated verification tests
├── frontend/                 # React 18 Single-Page Application (SPA)
│   ├── src/                  # React components, pages, context, and styles
│   ├── public/               # Public assets & HTML template
│   └── package.json          # Frontend dependencies (Bootstrap 5, Axios, React Router)
├── mysql_data/               # MySQL 8.0 data directory (Port 3307)
├── chromadb_store/           # ChromaDB vector database (user-isolated collections)
├── media/                    # Uploaded user documents and sales collaterals
├── docs/                     # System architecture & technical documentation
├── .env                      # Environment configuration variables
├── .env.example              # Environment variable template
├── .gitignore                # Git ignore patterns
├── COMMANDS.txt              # Step-by-step PowerShell commands guide
└── README.md                 # Project documentation
```

---

## ⚡ Quick Start Guide

> 📖 **Complete PowerShell commands**: See the dedicated [COMMANDS.txt](file:///d:/AI%20SDR/COMMANDS.txt) file in the root folder for step-by-step commands to run MySQL, Backend, and Frontend in separate terminals.

### 1. Configure Environment (`.env`)
Create a `.env` file in the root folder:
```ini
SECRET_KEY=your-django-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# OpenAI API Key (Set your key or leave 'demo' for intelligent offline synthesis)
OPENAI_API_KEY=demo

# MySQL Database (Port 3307)
DB_ENGINE=django.db.backends.mysql
DB_NAME=ai_sdr_db
DB_USER=root
DB_PASSWORD=
DB_HOST=127.0.0.1
DB_PORT=3307
```

### 2. Run Database Migrations
```powershell
python backend/init_db.py
python backend/manage.py migrate
python backend/init_admin.py
```
> Default Superuser: `shanthi` / Password: `Reddaiah@3059`

### 3. Run the Application
Start the Django backend:
```powershell
cd backend
python manage.py runserver 127.0.0.1:8000
```

Open your browser:
- **React Enterprise Workspace**: [http://127.0.0.1:8000/app/](http://127.0.0.1:8000/app/)
- **REST API Endpoints**: [http://127.0.0.1:8000/api/](http://127.0.0.1:8000/api/)
- **Django Admin**: [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)

For React development with live hot-reloading:
```powershell
cd frontend
npm start
```

---

## 🧪 Automated End-to-End Test Suite

Run the comprehensive test suite verifying all 12 core enterprise workflows:
```powershell
python backend/test_enterprise_e2e.py
```
Verifies:
1. User registration & Token authentication
2. MySQL telemetry statistics
3. PDF text extraction with PyMuPDF
4. ChromaDB RAG chunking & page preservation
5. Truthful question answering & verified citation attribution
6. LangGraph chat session workflow
7. 8-dimension company research generation
8. ReportLab binary PDF report download
9. AI outreach generation and inline editing
10. Multi-tenant document privacy and vector isolation
11. Safe vector cleanup upon document deletion
