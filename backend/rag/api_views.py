import os
import logging
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser

from .models import UploadedDocument
from .serializers import UploadedDocumentSerializer
from .services import index_document, delete_document_vectors, retrieve_relevant_chunks, generate_rag_answer

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {
    'pdf': UploadedDocument.TYPE_PDF,
    'docx': UploadedDocument.TYPE_DOCX,
    'doc': UploadedDocument.TYPE_DOCX,
    'xlsx': UploadedDocument.TYPE_XLSX,
    'xls': UploadedDocument.TYPE_XLSX,
    'csv': UploadedDocument.TYPE_CSV,
    'txt': UploadedDocument.TYPE_TXT
}
MAX_FILE_SIZE = 25 * 1024 * 1024  # 25MB limit


class DocumentListCreateAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get(self, request):
        docs = UploadedDocument.objects.filter(user=request.user)
        category = request.GET.get('category', '').strip()
        status_filter = request.GET.get('status', '').strip()
        search = request.GET.get('search', '').strip()

        if category:
            docs = docs.filter(category__iexact=category)
        if status_filter:
            docs = docs.filter(status=status_filter)
        if search:
            docs = docs.filter(title__icontains=search) | docs.filter(file_name__icontains=search)

        serializer = UploadedDocumentSerializer(docs, many=True)
        return Response({
            'count': docs.count(),
            'documents': serializer.data
        })

    def post(self, request):
        file_obj = request.FILES.get('file')
        title = request.data.get('title', '').strip()
        category = request.data.get('category', 'General').strip()

        if not file_obj:
            return Response({'error': 'No file uploaded.'}, status=status.HTTP_400_BAD_REQUEST)

        # Check file extension
        orig_name = file_obj.name
        ext = orig_name.rsplit('.', 1)[-1].lower() if '.' in orig_name else ''
        if ext not in ALLOWED_EXTENSIONS:
            return Response({
                'error': f'Unsupported file type ".{ext}". Supported formats: PDF, DOCX, XLSX, CSV, TXT.'
            }, status=status.HTTP_400_BAD_REQUEST)

        # Check file size
        if file_obj.size > MAX_FILE_SIZE:
            return Response({
                'error': f'File exceeds 25MB limit (Current size: {file_obj.size / (1024*1024):.1f}MB).'
            }, status=status.HTTP_400_BAD_REQUEST)

        doc_title = title if title else orig_name.rsplit('.', 1)[0].replace('_', ' ').replace('-', ' ').title()

        doc = UploadedDocument.objects.create(
            user=request.user,
            title=doc_title,
            file=file_obj,
            file_name=orig_name,
            file_type=ALLOWED_EXTENSIONS[ext],
            file_size=file_obj.size,
            category=category or 'General',
            status=UploadedDocument.STATUS_PENDING
        )

        # Run indexing pipeline
        indexed_ok = index_document(doc.id)
        doc.refresh_from_db()

        serializer = UploadedDocumentSerializer(doc)
        return Response({
            'message': 'Document uploaded and indexed successfully!' if indexed_ok else 'Document uploaded, but indexing encountered an issue.',
            'document': serializer.data
        }, status=status.HTTP_201_CREATED)


class DocumentDetailAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, pk, user):
        try:
            return UploadedDocument.objects.get(pk=pk, user=user)
        except UploadedDocument.DoesNotExist:
            return None

    def get(self, request, pk):
        doc = self.get_object(pk, request.user)
        if not doc:
            return Response({'error': 'Document not found or access denied.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(UploadedDocumentSerializer(doc).data)

    def delete(self, request, pk):
        doc = self.get_object(pk, request.user)
        if not doc:
            return Response({'error': 'Document not found or access denied.'}, status=status.HTTP_404_NOT_FOUND)

        # Step 1: Delete ChromaDB vectors
        delete_document_vectors(document_id=doc.id, user_id=request.user.id)

        # Step 2: Delete disk file safely
        try:
            if doc.file and os.path.exists(doc.file.path):
                os.remove(doc.file.path)
        except Exception as e:
            logger.warning(f"Could not remove physical file for doc {doc.id}: {e}")

        # Step 3: Delete DB record
        doc.delete()
        return Response({'message': 'Document and corresponding vectors deleted successfully.'})


class DocumentReindexAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        try:
            doc = UploadedDocument.objects.get(pk=pk, user=request.user)
        except UploadedDocument.DoesNotExist:
            return Response({'error': 'Document not found.'}, status=status.HTTP_404_NOT_FOUND)

        indexed = index_document(doc.id)
        doc.refresh_from_db()
        return Response({
            'message': 'Document re-indexed successfully!' if indexed else 'Re-indexing failed.',
            'document': UploadedDocumentSerializer(doc).data
        })


class DirectRAGQueryAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        query = request.data.get('query', '').strip()
        document_id = request.data.get('document_id')
        top_k = int(request.data.get('top_k', 4))

        if not query:
            return Response({'error': 'Query text is required.'}, status=status.HTTP_400_BAD_REQUEST)

        result = generate_rag_answer(
            question=query,
            user_id=request.user.id,
            document_id=document_id
        )
        return Response(result)
