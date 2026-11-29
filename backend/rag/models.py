from django.db import models
from django.contrib.auth.models import User

class UploadedDocument(models.Model):
    """
    Stores documents (PDF, Word, Excel, CSV, TXT) uploaded by users
    for RAG enterprise document intelligence and vector retrieval.
    """
    STATUS_PENDING = 'pending'
    STATUS_PROCESSING = 'processing'
    STATUS_INDEXED = 'indexed'
    STATUS_FAILED = 'failed'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_PROCESSING, 'Processing'),
        (STATUS_INDEXED, 'Indexed'),
        (STATUS_FAILED, 'Failed'),
    ]

    TYPE_PDF = 'pdf'
    TYPE_DOCX = 'docx'
    TYPE_XLSX = 'xlsx'
    TYPE_CSV = 'csv'
    TYPE_TXT = 'txt'

    FILE_TYPE_CHOICES = [
        (TYPE_PDF, 'PDF Document'),
        (TYPE_DOCX, 'Word Document (.docx)'),
        (TYPE_XLSX, 'Excel Spreadsheet (.xlsx)'),
        (TYPE_CSV, 'CSV Document (.csv)'),
        (TYPE_TXT, 'Plain Text (.txt)'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='documents')
    title = models.CharField(max_length=255, help_text="Document Title or Description")
    file = models.FileField(upload_to='documents/', help_text="Uploaded Document File")
    file_name = models.CharField(max_length=255, help_text="Original File Name")
    file_type = models.CharField(max_length=20, choices=FILE_TYPE_CHOICES, default=TYPE_PDF)
    file_size = models.BigIntegerField(default=0, help_text="File size in bytes")
    page_count = models.IntegerField(default=1, help_text="Page, row, or section count")
    chunk_count = models.IntegerField(default=0, help_text="Number of text chunks created")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING, db_index=True)
    error_message = models.TextField(blank=True, default='')
    summary = models.TextField(blank=True, default='', help_text="Executive summary of document")
    category = models.CharField(max_length=100, blank=True, default='General', help_text="Folder or Tag")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"{self.title} ({self.file_name})"

    @property
    def human_file_size(self):
        if self.file_size < 1024:
            return f"{self.file_size} B"
        elif self.file_size < 1024 * 1024:
            return f"{self.file_size / 1024:.1f} KB"
        else:
            return f"{self.file_size / (1024 * 1024):.1f} MB"
