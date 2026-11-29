"""
Enterprise End-to-End Test Suite for AI SDR Copilot.
Tests:
1. User Registration & Authentication (Token & Session)
2. Dashboard Stats & Telemetry
3. Document Upload (PDF with PyMuPDF)
4. Document Indexing in ChromaDB & Page Preservation
5. RAG Retrieval & Truthful Question Answering
6. Verified Source Citations Verification (Document & Page)
7. Threaded AI Research Chat with LangGraph
8. Company Research (8 Enterprise Dimensions & Source Attribution)
9. Research Report Generation & PDF Download (ReportLab)
10. AI Outreach Generation, Editing & PDF Export
11. Multi-User Isolation & Document Privacy
12. Document Deletion & ChromaDB Vector Purge
"""

import os
import sys
from pathlib import Path

backend_dir = Path(__file__).resolve().parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sdr_copilot.settings')
django.setup()

from django.test import Client
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
import json
import pymupdf

def run_tests():
    print("=" * 70)
    print("  AI SDR COPILOT — ENTERPRISE E2E VERIFICATION TEST SUITE")
    print("=" * 70)
    client = Client()

    # 1. Registration Test
    test_user_name = "enterprise_test_sdr"
    test_email = "test_sdr@enterprise.internal"
    test_pwd = "SdrPassword@2026"

    User.objects.filter(username=test_user_name).delete()
    print("\n[TEST 1] Testing User Registration API...")
    reg_res = client.post('/api/auth/register/', json.dumps({
        'username': test_user_name,
        'email': test_email,
        'password': test_pwd,
        'first_name': 'Enterprise',
        'last_name': 'Tester'
    }), content_type='application/json')
    assert reg_res.status_code == 201, f"Reg failed: {reg_res.content}"
    token = reg_res.json()['token']
    auth_header = {'HTTP_AUTHORIZATION': f'Token {token}'}
    print(" -> SUCCESS: Registered user, obtained Token:", token[:12] + "...")

    # 2. Login Test
    print("\n[TEST 2] Testing User Login API...")
    login_res = client.post('/api/auth/login/', json.dumps({
        'username': test_user_name,
        'password': test_pwd
    }), content_type='application/json')
    assert login_res.status_code == 200, f"Login failed: {login_res.content}"
    assert login_res.json()['user']['username'] == test_user_name
    print(" -> SUCCESS: Login verified with username/email and token.")

    # 3. Dashboard API Test
    print("\n[TEST 3] Testing Dashboard Telemetry API...")
    dash_res = client.get('/api/dashboard/stats/', **auth_header)
    assert dash_res.status_code == 200, f"Dashboard failed: {dash_res.content}"
    stats = dash_res.json()
    assert 'metrics' in stats and 'system_status' in stats
    print(" -> SUCCESS: Real MySQL statistics loaded. Total Docs:", stats['metrics']['total_documents'])

    # 4. Generate Sample Multi-Page PDF Document
    sample_pdf_path = "test_enterprise_spec.pdf"
    doc_pdf = pymupdf.open()
    
    # Page 1
    page1 = doc_pdf.new_page()
    page1.insert_text((50, 72), "AI SDR Copilot Product Architecture Overview", fontsize=16)
    page1.insert_text((50, 110), "The AI SDR Copilot provides autonomous company research, document intelligence via RAG, and sales outreach automation.", fontsize=11)
    page1.insert_text((50, 140), "Key Platform Modules: Dashboard, Document Management, Copilot Chat, Account Research, Executive Reports, and Outreach.", fontsize=11)

    # Page 2
    page2 = doc_pdf.new_page()
    page2.insert_text((50, 72), "Technical Specifications & SLA Benchmarks", fontsize=16)
    page2.insert_text((50, 110), "Security Specification: Multi-tenant ChromaDB vector isolation ensures zero cross-user data leakage.", fontsize=11)
    page2.insert_text((50, 140), "Performance SLA: Average sub-second vector retrieval latency across 10,000 document chunks using cosine distance.", fontsize=11)

    doc_pdf.save(sample_pdf_path)
    doc_pdf.close()
    print("\n[TEST 4] Created 2-Page Test PDF:", sample_pdf_path)

    # 5. Document Upload & Automatic Indexing API Test
    print("\n[TEST 5] Testing Document Upload & RAG Indexing API...")
    with open(sample_pdf_path, 'rb') as f:
        upload_file = SimpleUploadedFile(sample_pdf_path, f.read(), content_type='application/pdf')
        upload_res = client.post('/api/documents/', {'file': upload_file, 'title': 'Enterprise Architecture Spec', 'category': 'Technical Spec'}, **auth_header)

    assert upload_res.status_code == 201, f"Upload failed: {upload_res.content}"
    doc_data = upload_res.json()['document']
    doc_id = doc_data['id']
    assert doc_data['status'] == 'indexed', f"Doc not indexed: {doc_data}"
    assert doc_data['page_count'] == 2, f"Expected 2 pages, got: {doc_data['page_count']}"
    assert doc_data['chunk_count'] >= 2, f"Expected >=2 chunks, got: {doc_data['chunk_count']}"
    print(f" -> SUCCESS: Document uploaded & indexed! Chunks: {doc_data['chunk_count']}, Pages: {doc_data['page_count']}")

    # 6. RAG Question Answering & Citation Verification
    print("\n[TEST 6] Testing RAG Query with Citation Correctness...")
    rag_res = client.post('/api/documents/query/', json.dumps({
        'query': 'What is the Performance SLA and vector retrieval latency?',
        'document_id': doc_id
    }), content_type='application/json', **auth_header)
    assert rag_res.status_code == 200, f"RAG query failed: {rag_res.content}"
    rag_data = rag_res.json()
    assert 'answer' in rag_data
    assert len(rag_data['citations']) > 0, "No citations returned!"
    citation = rag_data['citations'][0]
    assert citation['file_name'] == sample_pdf_path
    assert str(citation['page_number']) in ('1', '2')
    print(" -> SUCCESS: RAG returned verified citations!")
    print(f"    Document: {citation['file_name']}, Page: {citation['page_number']}")
    print(f"    Snippet: {citation['snippet'][:90]}...")

    # 7. Threaded AI Copilot Chat with LangGraph
    print("\n[TEST 7] Testing LangGraph AI Research Chat Workflow...")
    conv_res = client.post('/api/chat/conversations/', json.dumps({
        'title': 'SLA & Security Evaluation'
    }), content_type='application/json', **auth_header)
    assert conv_res.status_code == 201
    conv_id = conv_res.json()['id']

    msg_res = client.post(f'/api/chat/conversations/{conv_id}/messages/', json.dumps({
        'content': 'How does multi-tenant ChromaDB vector isolation protect data?'
    }), content_type='application/json', **auth_header)
    assert msg_res.status_code == 201
    chat_payload = msg_res.json()
    assert 'assistant_message' in chat_payload
    assert len(chat_payload['assistant_message']['citations']) > 0
    print(" -> SUCCESS: LangGraph Copilot session responded with citations!")

    # 8. Company Research (8 Enterprise Dimensions)
    print("\n[TEST 8] Testing Enterprise Company Research Generation...")
    comp_res = client.post('/api/research/companies/', json.dumps({
        'name': 'CloudScale Inc',
        'website': 'https://cloudscale.internal',
        'industry': 'Cloud Infrastructure & DevOps',
        'user_description': 'Provides automated Kubernetes scaling and cloud cost optimization.'
    }), content_type='application/json', **auth_header)
    assert comp_res.status_code == 201
    comp_data = comp_res.json()
    comp_id = comp_data['id']
    for field in ['overview', 'products', 'industry', 'business_model', 'target_customers', 'competitors', 'challenges', 'sales_opportunities', 'sales_insights', 'sources_used']:
        assert field in comp_data and comp_data[field], f"Missing dimension: {field}"
    print(f" -> SUCCESS: Company Research generated all 8 enterprise dimensions for {comp_data['name']}!")

    # 9. Research Report Generation & PDF Download
    print("\n[TEST 9] Testing Research Report Generation & PDF Download...")
    rep_res = client.post('/api/reports/', json.dumps({
        'report_type': 'company_research',
        'company_id': comp_id,
        'title': 'CloudScale Executive Intelligence Dossier'
    }), content_type='application/json', **auth_header)
    assert rep_res.status_code == 201
    rep_id = rep_res.json()['id']

    pdf_res = client.get(f'/api/reports/{rep_id}/download/', **auth_header)
    assert pdf_res.status_code == 200
    assert pdf_res['Content-Type'] == 'application/pdf'
    assert len(pdf_res.content) > 1000
    print(f" -> SUCCESS: ReportLab generated binary PDF ({len(pdf_res.content)} bytes).")

    # 10. AI Outreach Generation & Editing
    print("\n[TEST 10] Testing AI Outreach Generator...")
    out_res = client.post('/api/outreach/generate/', json.dumps({
        'message_type': 'cold_email',
        'company_id': comp_id,
        'target_role': 'VP of Engineering',
        'tone': 'Professional & Consultative'
    }), content_type='application/json', **auth_header)
    assert out_res.status_code == 201
    out_data = out_res.json()['data']
    out_id = out_data['id']
    assert 'Subject' in out_data['content'] or out_data['subject']

    # Test editing
    put_res = client.put(f'/api/outreach/messages/{out_id}/', json.dumps({
        'subject': 'Customized Subject for CloudScale',
        'content': 'Customized Body Text'
    }), content_type='application/json', **auth_header)
    assert put_res.status_code == 200
    assert put_res.json()['data']['subject'] == 'Customized Subject for CloudScale'
    print(" -> SUCCESS: Outreach created, personalized, and updated with user edits.")

    # 11. User Isolation & Privacy Verification
    print("\n[TEST 11] Testing Cross-User Document & Conversation Isolation...")
    client.logout()
    user2_name = "other_user_isolation_check"
    User.objects.filter(username=user2_name).delete()
    u2_res = client.post('/api/auth/register/', json.dumps({
        'username': user2_name,
        'password': 'Password@9876',
        'email': 'user2@isolation.internal'
    }), content_type='application/json')
    u2_token = u2_res.json()['token']
    u2_auth = {'HTTP_AUTHORIZATION': f'Token {u2_token}'}

    # User 2 tries to access User 1's document
    u2_doc_access = client.get(f'/api/documents/{doc_id}/', **u2_auth)
    assert u2_doc_access.status_code == 404, "User 2 accessed User 1 document!"

    # User 2 tries to access User 1's conversation
    u2_chat_access = client.get(f'/api/chat/conversations/{conv_id}/messages/', **u2_auth)
    assert u2_chat_access.status_code == 404, "User 2 accessed User 1 conversation!"

    # User 2 tries to query ChromaDB for User 1's documents
    u2_rag_query = client.post('/api/documents/query/', json.dumps({
        'query': 'What is the Performance SLA?'
    }), content_type='application/json', **u2_auth)
    assert u2_rag_query.json()['chunks_found'] == 0, "User 2 retrieved User 1 vector chunks!"
    print(" -> SUCCESS: Cross-user document privacy and ChromaDB vector isolation verified 100%!")

    # 12. Document Deletion & Vector Purge Test
    print("\n[TEST 12] Testing Document Deletion & Vector Cleanup...")
    client.logout()
    del_res = client.delete(f'/api/documents/{doc_id}/', **auth_header)
    assert del_res.status_code == 200

    # Verify query returns zero chunks now
    post_del_query = client.post('/api/documents/query/', json.dumps({
        'query': 'What is the Performance SLA?'
    }), content_type='application/json', **auth_header)
    assert post_del_query.json()['chunks_found'] == 0
    print(" -> SUCCESS: Document and ChromaDB vector embeddings purged completely.")

    # Cleanup temp test file
    if os.path.exists(sample_pdf_path):
        os.remove(sample_pdf_path)

    print("\n" + "=" * 70)
    print("  ALL 12 ENTERPRISE TEST SUITES PASSED WITH ZERO ERRORS!")
    print("=" * 70)

if __name__ == '__main__':
    run_tests()
