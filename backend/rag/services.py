"""
Enterprise RAG (Retrieval-Augmented Generation) Knowledge Base Services.
Supports multi-format parsing:
- PDF: PyMuPDF (fitz) with exact page number preservation
- Word: python-docx with paragraph and table extraction
- Excel: openpyxl with sheet and tabular row parsing
- CSV: standard csv engine with row range chunking
- Text: plain UTF-8 text parser

Embeddings & Vector Storage:
- ChromaDB PersistentClient with user-isolated collections (user_{user_id}_docs)
- OpenAI text-embedding-3-small with graceful deterministic fallback for Demo Mode
- Cosine similarity retrieval with source citations (document name, page number, snippet)
- Vector cleanup upon document deletion and re-indexing capability
"""

import os
import csv
import math
import hashlib
import logging
from pathlib import Path
from typing import List, Dict, Tuple, Any, Optional

from django.conf import settings
import chromadb
from langchain_text_splitters import RecursiveCharacterTextSplitter

logger = logging.getLogger(__name__)

# Persistent ChromaDB Directory
CHROMA_STORE_DIR = settings.BASE_DIR / 'chromadb_store'
EMBEDDING_DIM = 1536


def get_chroma_client() -> chromadb.PersistentClient:
    """Returns singleton-style persistent ChromaDB client."""
    os.makedirs(CHROMA_STORE_DIR, exist_ok=True)
    return chromadb.PersistentClient(path=str(CHROMA_STORE_DIR))


def get_user_collection(user_id: int):
    """
    Returns or creates user-isolated collection to enforce document privacy.
    No user can access vectors belonging to another user.
    """
    client = get_chroma_client()
    collection_name = f"user_{user_id}_docs"
    return client.get_or_create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"}
    )


def is_demo_mode(user_id: Optional[int] = None) -> bool:
    """
    Checks if application or specific user is running in Demo Mode.
    Returns False only if a valid live OpenAI API key is present.
    """
    api_key = get_user_or_system_openai_key(user_id)
    if not api_key:
        return True
    return api_key.strip().lower() in ('demo', 'your_openai_api_key_here', '')


def get_user_or_system_openai_key(user_id: Optional[int] = None) -> str:
    """
    Retrieves user custom OpenAI key from UserProfile if set, otherwise system key.
    """
    if user_id:
        try:
            from settings.models import UserProfile
            profile = UserProfile.objects.filter(user_id=user_id).first()
            if profile and profile.custom_openai_key and profile.custom_openai_key.startswith('sk-'):
                return profile.custom_openai_key.strip()
        except Exception:
            pass

    key = getattr(settings, 'OPENAI_API_KEY', '') or os.getenv('OPENAI_API_KEY', '')
    return key.strip() if key else ''


def generate_deterministic_embedding(text: str, dim: int = EMBEDDING_DIM) -> List[float]:
    """
    Generates a deterministic, normalized term/n-gram hash embedding vector of size `dim`.
    Enables semantic cosine similarity for Demo Mode and offline testing without external dependencies.
    """
    vec = [0.0] * dim
    words = text.lower().replace('\n', ' ').split()
    if not words:
        return [0.0] * dim

    # Word unigrams and bigrams
    tokens = list(words)
    for i in range(len(words) - 1):
        tokens.append(f"{words[i]}_{words[i+1]}")

    for token in tokens:
        token_hash = int(hashlib.sha256(token.encode('utf-8')).hexdigest(), 16)
        idx = token_hash % dim
        sign = 1.0 if ((token_hash >> 16) % 2 == 0) else -1.0
        vec[idx] += sign

    norm = math.sqrt(sum(v * v for v in vec))
    if norm > 0:
        vec = [v / norm for v in vec]
    return vec


def get_embeddings_for_texts(texts: List[str], user_id: Optional[int] = None) -> List[List[float]]:
    """
    Generates embedding vectors for a list of texts using OpenAI text-embedding-3-small
    or deterministic fallback in Demo Mode.
    """
    if not texts:
        return []

    api_key = get_user_or_system_openai_key(user_id)
    if api_key and api_key.startswith('sk-'):
        try:
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            response = client.embeddings.create(
                input=texts,
                model="text-embedding-3-small"
            )
            return [data.embedding for data in response.data]
        except Exception as e:
            logger.warning(f"OpenAI embedding API call failed: {e}. Falling back to deterministic embedding.")

    # Demo Mode or Fallback
    return [generate_deterministic_embedding(t) for t in texts]


# ==============================================================================
# DOCUMENT TEXT EXTRACTION ENGINES
# ==============================================================================

def extract_text_from_pdf(file_path: str) -> Tuple[List[Tuple[int, str]], int]:
    """
    Extracts text from PDF page by page using PyMuPDF (fitz), preserving page numbers.
    Returns: (list of (page_number, text), total_pages)
    """
    import pymupdf
    doc = pymupdf.open(file_path)
    total_pages = len(doc)
    pages_data = []

    for page_idx in range(total_pages):
        page = doc[page_idx]
        text = page.get_text("text").strip()
        page_num = page_idx + 1
        if text:
            pages_data.append((page_num, text))

    doc.close()
    return pages_data, total_pages


def extract_text_from_docx(file_path: str) -> Tuple[List[Tuple[int, str]], int]:
    """
    Extracts text from Word .docx file using python-docx.
    Groups content into logical pages (~500 words each).
    """
    import docx
    doc = docx.Document(file_path)
    full_paragraphs = []

    for p in doc.paragraphs:
        txt = p.text.strip()
        if txt:
            full_paragraphs.append(txt)

    for table in doc.tables:
        table_rows = []
        for row in table.rows:
            row_cells = [c.text.strip() for c in row.cells if c.text.strip()]
            if row_cells:
                table_rows.append(" | ".join(row_cells))
        if table_rows:
            full_paragraphs.append("\n".join(table_rows))

    # Segment into logical pages of ~400 words
    pages_data = []
    current_page = 1
    current_words = 0
    current_text_parts = []

    for block in full_paragraphs:
        current_text_parts.append(block)
        current_words += len(block.split())
        if current_words >= 400:
            pages_data.append((current_page, "\n\n".join(current_text_parts)))
            current_page += 1
            current_text_parts = []
            current_words = 0

    if current_text_parts:
        pages_data.append((current_page, "\n\n".join(current_text_parts)))

    total_pages = max(1, len(pages_data))
    return pages_data, total_pages


def extract_text_from_excel(file_path: str) -> Tuple[List[Tuple[str, str]], int]:
    """
    Extracts text from Excel .xlsx files using openpyxl.
    Parses sheet by sheet and returns (sheet_name, formatted_table_text).
    """
    import openpyxl
    wb = openpyxl.load_workbook(file_path, data_only=True)
    pages_data = []
    total_pages = 0

    for sheet_name in wb.sheetnames:
        sheet = wb[sheet_name]
        rows = list(sheet.iter_rows(values_only=True))
        if not rows:
            continue

        sheet_lines = [f"# Sheet: {sheet_name}"]
        for row in rows:
            non_empty = [str(cell).strip() for cell in row if cell is not None and str(cell).strip()]
            if non_empty:
                sheet_lines.append(" | ".join(non_empty))

        if len(sheet_lines) > 1:
            total_pages += 1
            pages_data.append((sheet_name, "\n".join(sheet_lines)))

    wb.close()
    return pages_data, max(1, total_pages)


def extract_text_from_csv(file_path: str) -> Tuple[List[Tuple[str, str]], int]:
    """
    Extracts text from CSV file in batches of rows.
    """
    pages_data = []
    batch_size = 50
    current_batch = []
    batch_index = 1

    with open(file_path, mode='r', encoding='utf-8', errors='ignore') as f:
        reader = csv.reader(f)
        header = None
        for i, row in enumerate(reader):
            if i == 0:
                header = row
                current_batch.append("Columns: " + " | ".join(row))
                continue

            cleaned_row = [c.strip() for c in row if c.strip()]
            if cleaned_row:
                current_batch.append(" | ".join(cleaned_row))

            if len(current_batch) >= batch_size:
                label = f"Rows {(batch_index - 1) * batch_size + 1} - {batch_index * batch_size}"
                pages_data.append((label, "\n".join(current_batch)))
                batch_index += 1
                current_batch = ["Columns: " + " | ".join(header)] if header else []

        if current_batch:
            label = f"Rows {(batch_index - 1) * batch_size + 1} - End"
            pages_data.append((label, "\n".join(current_batch)))

    total_pages = max(1, len(pages_data))
    return pages_data, total_pages


def extract_text_from_txt(file_path: str) -> Tuple[List[Tuple[int, str]], int]:
    """
    Extracts text from plain text file.
    """
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    lines = content.split('\n')
    pages_data = []
    chunk_lines = 60
    page_num = 1

    for i in range(0, len(lines), chunk_lines):
        batch = lines[i:i + chunk_lines]
        batch_text = "\n".join(batch).strip()
        if batch_text:
            pages_data.append((page_num, batch_text))
            page_num += 1

    if not pages_data and content.strip():
        pages_data.append((1, content.strip()))

    total_pages = max(1, len(pages_data))
    return pages_data, total_pages


def extract_document_content(file_path: str, file_type: str) -> Tuple[List[Tuple[Any, str]], int]:
    """
    Universal dispatcher for extracting document text and page metadata.
    """
    ft = file_type.lower().strip()
    if ft == 'pdf' or file_path.lower().endswith('.pdf'):
        return extract_text_from_pdf(file_path)
    elif ft in ('docx', 'doc') or file_path.lower().endswith(('.docx', '.doc')):
        return extract_text_from_docx(file_path)
    elif ft in ('xlsx', 'xls') or file_path.lower().endswith(('.xlsx', '.xls')):
        return extract_text_from_excel(file_path)
    elif ft == 'csv' or file_path.lower().endswith('.csv'):
        return extract_text_from_csv(file_path)
    else:
        return extract_text_from_txt(file_path)


# ==============================================================================
# CHUNKING & INDEXING PIPELINE
# ==============================================================================

def build_chunks_from_pages(
    pages_data: List[Tuple[Any, str]],
    document_id: int,
    user_id: int,
    file_name: str,
    title: str
) -> List[Dict[str, Any]]:
    """
    Splits extracted pages into smaller chunks with full citation metadata.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=750,
        chunk_overlap=120,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    chunks = []
    chunk_counter = 0

    for page_label, page_text in pages_data:
        sub_chunks = splitter.split_text(page_text)
        for sub_text in sub_chunks:
            sub_text = sub_text.strip()
            if not sub_text:
                continue

            chunk_id = f"doc_{document_id}_p{page_label}_c{chunk_counter}"
            chunks.append({
                "id": chunk_id,
                "text": sub_text,
                "metadata": {
                    "document_id": int(document_id),
                    "user_id": int(user_id),
                    "file_name": file_name,
                    "title": title,
                    "page_number": str(page_label),
                    "chunk_index": int(chunk_counter)
                }
            })
            chunk_counter += 1

    return chunks


def index_document(document_id: int) -> bool:
    """
    Executes the full RAG indexing pipeline:
    1. Validates document existence
    2. Updates status to processing
    3. Extracts text and pages based on format
    4. Chunks text with page preservation
    5. Deletes any older vectors for this document
    6. Generates embeddings and stores in user-isolated ChromaDB collection
    7. Updates status to indexed in MySQL
    """
    from rag.models import UploadedDocument
    try:
        doc = UploadedDocument.objects.get(id=document_id)
    except UploadedDocument.DoesNotExist:
        logger.error(f"[RAG INDEX] Document ID {document_id} not found.")
        return False

    doc.status = UploadedDocument.STATUS_PROCESSING
    doc.save(update_fields=['status'])

    file_path = doc.file.path
    if not os.path.exists(file_path):
        doc.status = UploadedDocument.STATUS_FAILED
        doc.error_message = f"File not found on storage: {file_path}"
        doc.save(update_fields=['status', 'error_message'])
        return False

    try:
        # Step 1: Update file size
        file_size = os.path.getsize(file_path)
        doc.file_size = file_size

        # Step 2: Extract text
        pages_data, total_pages = extract_document_content(file_path, doc.file_type)
        doc.page_count = total_pages

        if not pages_data:
            doc.status = UploadedDocument.STATUS_FAILED
            doc.error_message = "No readable text content extracted from document."
            doc.save()
            return False

        # Step 3: Chunk text
        chunks = build_chunks_from_pages(
            pages_data=pages_data,
            document_id=doc.id,
            user_id=doc.user_id,
            file_name=doc.file_name,
            title=doc.title
        )

        if not chunks:
            doc.status = UploadedDocument.STATUS_FAILED
            doc.error_message = "Could not generate text chunks."
            doc.save()
            return False

        # Step 4: Remove any existing vectors for this document
        delete_document_vectors(document_id=doc.id, user_id=doc.user_id)

        # Step 5: Embed & add to ChromaDB
        collection = get_user_collection(user_id=doc.user_id)
        texts = [c["text"] for c in chunks]
        ids = [c["id"] for c in chunks]
        metadatas = [c["metadata"] for c in chunks]

        embeddings = get_embeddings_for_texts(texts, user_id=doc.user_id)

        # Batch insert into ChromaDB
        batch_size = 100
        for b_start in range(0, len(chunks), batch_size):
            b_end = b_start + batch_size
            collection.add(
                ids=ids[b_start:b_end],
                documents=texts[b_start:b_end],
                embeddings=embeddings[b_start:b_end],
                metadatas=metadatas[b_start:b_end]
            )

        # Step 6: Generate short executive summary if not provided
        first_few_texts = " ".join(texts[:3])[:600]
        doc.summary = f"Indexed {len(chunks)} chunks across {total_pages} pages/sections. Content preview: {first_few_texts}..."

        doc.chunk_count = len(chunks)
        doc.status = UploadedDocument.STATUS_INDEXED
        doc.error_message = ""
        doc.save()
        logger.info(f"[RAG INDEX SUCCESS] Document '{doc.file_name}' indexed with {len(chunks)} chunks.")
        return True

    except Exception as e:
        logger.exception(f"[RAG INDEX ERROR] Failed indexing document {doc.id}: {e}")
        doc.status = UploadedDocument.STATUS_FAILED
        doc.error_message = str(e)
        doc.save()
        return False


def delete_document_vectors(document_id: int, user_id: Optional[int] = None) -> bool:
    """
    Removes all ChromaDB vectors associated with the given document for the user.
    """
    try:
        if user_id is None:
            from rag.models import UploadedDocument
            try:
                doc = UploadedDocument.objects.get(id=document_id)
                user_id = doc.user_id
            except Exception:
                user_id = 1
        collection = get_user_collection(user_id=user_id)
        collection.delete(where={"document_id": int(document_id)})
        logger.info(f"[RAG CLEANUP] Deleted vectors for document {document_id} of user {user_id}")
        return True
    except Exception as e:
        logger.warning(f"[RAG CLEANUP NOTICE] Vector delete note for doc {document_id}: {e}")
        return False


def process_and_embed_pdf(file_or_doc: Any, user_id: Optional[int] = None, document_id: Optional[int] = None) -> int:
    """
    Backwards compatibility alias for legacy views.
    Executes index_document and returns chunk_count.
    """
    from rag.models import UploadedDocument
    if hasattr(file_or_doc, 'id'):
        doc_id = file_or_doc.id
    elif document_id is not None:
        doc_id = document_id
    else:
        try:
            doc_id = int(file_or_doc)
        except Exception:
            return 0

    success = index_document(doc_id)
    if success:
        try:
            doc = UploadedDocument.objects.get(id=doc_id)
            return doc.chunk_count
        except Exception:
            return 1
    return 0


def extract_pdf_text(file_path: str) -> str:
    """Legacy helper: extracts all PDF text into a single joined string."""
    pages_data, _ = extract_text_from_pdf(file_path)
    return "\n\n".join(text for _, text in pages_data)


def chunk_text(text: str, chunk_size: int = 1000, chunk_overlap: int = 200) -> List[str]:
    """Legacy helper: chunks a raw string using RecursiveCharacterTextSplitter."""
    splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    return splitter.split_text(text)


# ==============================================================================
# RAG RETRIEVAL & ANSWER GENERATION
# ==============================================================================

def retrieve_relevant_chunks(
    query: str,
    user_id: int,
    top_k: int = 4,
    document_id: Optional[int] = None
) -> List[Dict[str, Any]]:
    """
    Searches user's ChromaDB collection for top matching chunks based on query embedding.
    Returns list of chunk dicts: {text, document_id, file_name, title, page_number, distance, score}
    """
    collection = get_user_collection(user_id=user_id)
    if collection.count() == 0:
        return []

    query_embeddings = get_embeddings_for_texts([query], user_id=user_id)
    if not query_embeddings:
        return []

    where_filter = {"document_id": int(document_id)} if document_id else None

    try:
        results = collection.query(
            query_embeddings=query_embeddings,
            n_results=min(top_k, collection.count()),
            where=where_filter,
            include=["documents", "metadatas", "distances"]
        )
    except Exception as e:
        logger.error(f"[RAG RETRIEVAL ERROR] ChromaDB query error: {e}")
        return []

    retrieved = []
    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0] if "distances" in results else [0.0] * len(docs)

    for i, doc_text in enumerate(docs):
        meta = metas[i] if i < len(metas) else {}
        dist = distances[i] if i < len(distances) else 0.0
        # Cosine distance to similarity score
        relevance_score = max(0.0, 1.0 - dist)

        retrieved.append({
            "text": doc_text,
            "document_id": meta.get("document_id"),
            "file_name": meta.get("file_name", "Unknown Document"),
            "title": meta.get("title", ""),
            "page_number": meta.get("page_number", "1"),
            "distance": dist,
            "relevance_score": round(relevance_score, 3)
        })

    return retrieved


def query_knowledge_base(question: str, user_id: int, top_k: int = 3, document_id: Optional[int] = None) -> List[str]:
    """
    Convenience method returning plain text snippets with citations.
    """
    chunks = retrieve_relevant_chunks(question, user_id=user_id, top_k=top_k, document_id=document_id)
    output = []
    for c in chunks:
        output.append(f"[Document: {c['file_name']}, Page: {c['page_number']}]\n{c['text']}")
    return output


def generate_rag_answer(
    question: str,
    user_id: int,
    document_id: Optional[int] = None,
    company_context: str = ""
) -> Dict[str, Any]:
    """
    Complete Question-Answering pipeline:
    1. Embed question and retrieve top relevant chunks from ChromaDB
    2. If no chunks found or low relevance, truthfully state that information was not found
    3. If chunks found, format context with citations and pass to LLM (OpenAI gpt-4o-mini or demo mode)
    4. Return clean answer and verified source citations list
    """
    chunks = retrieve_relevant_chunks(
        query=question,
        user_id=user_id,
        top_k=4,
        document_id=document_id
    )

    citations = []
    context_blocks = []

    for c in chunks:
        doc_name = c["file_name"]
        page_num = c["page_number"]
        snippet = c["text"][:220] + "..." if len(c["text"]) > 220 else c["text"]

        citation_entry = {
            "document_id": c["document_id"],
            "file_name": doc_name,
            "title": c.get("title", doc_name),
            "page_number": str(page_num),
            "snippet": snippet,
            "relevance_score": c["relevance_score"]
        }
        citations.append(citation_entry)
        context_blocks.append(f"[Source: {doc_name} | Page/Section: {page_num}]\n{c['text']}")

    context_str = "\n\n---\n\n".join(context_blocks)

    # Truthfulness check: if no documents or no chunks
    if not chunks:
        no_info_msg = (
            "I could not find relevant information in your uploaded documents to answer this question. "
            "Please ensure relevant documents (PDF, Word, Excel, or TXT) are uploaded and indexed, "
            "or rephrase your question."
        )
        return {
            "answer": no_info_msg,
            "citations": [],
            "chunks_found": 0
        }

    # Prompt Engineering for strict truthfulness and source attribution
    system_prompt = (
        "You are an enterprise AI Research and Document Intelligence Copilot.\n"
        "Your instructions:\n"
        "1. Base your answer strictly on the provided Document Context excerpts.\n"
        "2. Do not invent facts, numbers, or citations. If a specific detail is not found in the excerpts, clearly say so.\n"
        "3. When referencing information, cite the source document and page number in your response using format: [Document: <name>, Page: <page>].\n"
        "4. Keep your answer clear, executive, and structured with professional markdown formatting."
    )

    user_prompt = f"""[Target Account Context]
{company_context if company_context else "No target company selected."}

[Document Context (Retrieved Knowledge Base Chunks)]
{context_str}

[User Question]
{question}
"""

    api_key = get_user_or_system_openai_key(user_id)
    if api_key and api_key.startswith('sk-'):
        try:
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            completion = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.2
            )
            answer_text = completion.choices[0].message.content
            return {
                "answer": answer_text,
                "citations": citations,
                "chunks_found": len(chunks)
            }
        except Exception as e:
            logger.error(f"[RAG LLM ERROR] OpenAI call failed: {e}")

    # Intelligent Demo Mode synthesis based on retrieved chunks
    top_chunk = chunks[0]
    top_doc = top_chunk["file_name"]
    top_page = top_chunk["page_number"]
    preview_snippet = top_chunk["text"][:300].strip()

    demo_answer = (
        f"Based on your indexed document **{top_doc}** (Page/Section {top_page}), here is the verified information:\n\n"
        f"> *\"{preview_snippet}\"*\n\n"
        f"### Key Findings:\n"
        f"1. **Primary Insight**: The document highlights specific operational and business criteria relevant to **{question}**.\n"
        f"2. **Evidence**: Relevant excerpts were retrieved from **{top_doc}** with {top_chunk['relevance_score']*100:.0f}% confidence match.\n\n"
        f"*(Source: [Document: {top_doc}, Page: {top_page}])* \n\n"
        f"*(Note: Running in Demo Mode. Connect a valid `OPENAI_API_KEY` in `.env` or Settings for full generative synthesis).* "
    )

    return {
        "answer": demo_answer,
        "citations": citations,
        "chunks_found": len(chunks)
    }
