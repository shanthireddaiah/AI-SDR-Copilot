# AI SDR Copilot — Technical Architecture & System Guide

## 1. System Overview
**AI SDR Copilot** is an enterprise AI Sales Development Representative (SDR) assistant and document intelligence platform. It automates 8-dimension company research, multi-format RAG document ingestion, verified source citation retrieval, and personalized multi-channel outreach generation.

## 2. Technology Stack
- **Backend Framework**: Python 3.14, Django 5.x, Django REST Framework (DRF)
- **Frontend Architecture**: React 18 SPA (JavaScript, Bootstrap 5, React Router 6, Axios)
- **Database**: MySQL 8.0 (configured with utf8mb4 collation)
- **Vector Store**: ChromaDB `PersistentClient` with multi-tenant user-isolated collections (`user_{user_id}_docs`)
- **AI & RAG Engine**: LangChain, LangGraph `StateGraph`, OpenAI API (`gpt-4o-mini`, `text-embedding-3-small`) with built-in zero-dependency Demo Mode fallback
- **Document Extractors**:
  - PDF: PyMuPDF (`fitz`) with exact page number retention
  - Word: `python-docx`
  - Excel: `openpyxl`
  - CSV & TXT: Python standard parsing engines
- **Export Engine**: `reportlab` for generating corporate, branded PDF dossiers

## 3. Core Modules & Endpoints
- **Executive Dashboard** (`/api/dashboard/stats/`): Live database telemetry, document statuses, and campaign metrics.
- **Document Management** (`/api/documents/`): Multi-format upload, background indexing, and automatic ChromaDB cascade purging on deletion.
- **RAG Direct Query** (`/api/documents/query/`): Semantic similarity search with exact document name and page number citations.
- **AI Copilot Chat** (`/api/chat/conversations/`): 4-node LangGraph state machine orchestrating company context, semantic vector retrieval, citation formatting, and LLM answer generation.
- **8-Dimension Company Research** (`/api/research/companies/`): Overview, products, ICP, business model, competitors, challenges, sales opportunities, and sources used.
- **Executive PDF Reports** (`/api/reports/`): Board-ready PDF generation via ReportLab.
- **AI Outreach Campaigns** (`/api/outreach/messages/`): 6 message formats with in-place rich text editing.

## 4. Multi-Tenant Security & Isolation
Every database query is scoped to `request.user`. Vector embeddings are indexed into separate ChromaDB collections per user ID (`user_{user_id}_docs`), preventing any cross-user data leakage.
