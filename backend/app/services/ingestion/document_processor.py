"""
Document ingestion and text extraction service
"""
import os
import mimetypes
from pathlib import Path
from typing import Optional, Dict, Any
import email
from email import policy
from email.parser import BytesParser
import PyPDF2
import docx
from app.core.config import settings


class DocumentProcessor:
    """
    Service for processing various document types and extracting text
    """

    def __init__(self):
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    def save_uploaded_file(self, file_content: bytes, filename: str) -> str:
        """
        Save an uploaded file to disk

        Args:
            file_content: Binary file content
            filename: Original filename

        Returns:
            Path where file was saved
        """
        # Create unique filename to avoid conflicts
        timestamp = int(os.path.getmtime(__file__) * 1000)
        safe_filename = f"{timestamp}_{filename}"
        file_path = self.upload_dir / safe_filename

        with open(file_path, 'wb') as f:
            f.write(file_content)

        return str(file_path)

    def extract_text(self, file_path: str) -> tuple[str, Dict[str, Any]]:
        """
        Extract text from a document file

        Args:
            file_path: Path to the document file

        Returns:
            Tuple of (extracted_text, metadata_dict)
        """
        file_type = self._detect_file_type(file_path)
        metadata = {"file_type": file_type}

        if file_type == "application/pdf":
            text, pdf_metadata = self._extract_from_pdf(file_path)
            metadata.update(pdf_metadata)
            return text, metadata

        elif file_type in ["application/vnd.openxmlformats-officedocument.wordprocessingml.document", "application/msword"]:
            text, docx_metadata = self._extract_from_docx(file_path)
            metadata.update(docx_metadata)
            return text, metadata

        elif file_type == "message/rfc822" or file_path.endswith('.eml'):
            text, email_metadata = self._extract_from_email(file_path)
            metadata.update(email_metadata)
            return text, metadata

        elif file_type.startswith("text/"):
            text = self._extract_from_text(file_path)
            return text, metadata

        else:
            raise ValueError(f"Unsupported file type: {file_type}")

    def _detect_file_type(self, file_path: str) -> str:
        """Detect MIME type of file"""
        mime_type, _ = mimetypes.guess_type(file_path)
        return mime_type or "application/octet-stream"

    def _extract_from_pdf(self, file_path: str) -> tuple[str, Dict[str, Any]]:
        """Extract text from PDF"""
        text_parts = []
        metadata = {}

        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)

            # Extract metadata
            if pdf_reader.metadata:
                metadata["title"] = pdf_reader.metadata.get("/Title", "")
                metadata["author"] = pdf_reader.metadata.get("/Author", "")
                metadata["subject"] = pdf_reader.metadata.get("/Subject", "")
                metadata["creator"] = pdf_reader.metadata.get("/Creator", "")
                metadata["creation_date"] = pdf_reader.metadata.get("/CreationDate", "")

            metadata["num_pages"] = len(pdf_reader.pages)

            # Extract text from all pages
            for page_num, page in enumerate(pdf_reader.pages, 1):
                try:
                    text = page.extract_text()
                    if text.strip():
                        text_parts.append(f"--- Page {page_num} ---\n{text}")
                except Exception as e:
                    print(f"Error extracting text from page {page_num}: {e}")
                    continue

        full_text = "\n\n".join(text_parts)
        return full_text, metadata

    def _extract_from_docx(self, file_path: str) -> tuple[str, Dict[str, Any]]:
        """Extract text from DOCX"""
        try:
            doc = docx.Document(file_path)
            metadata = {
                "num_paragraphs": len(doc.paragraphs),
                "num_tables": len(doc.tables)
            }

            # Extract core properties if available
            if hasattr(doc.core_properties, 'title'):
                metadata["title"] = doc.core_properties.title
            if hasattr(doc.core_properties, 'author'):
                metadata["author"] = doc.core_properties.author
            if hasattr(doc.core_properties, 'subject'):
                metadata["subject"] = doc.core_properties.subject
            if hasattr(doc.core_properties, 'created'):
                metadata["created"] = str(doc.core_properties.created)

            # Extract text from paragraphs
            paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]

            # Extract text from tables
            table_texts = []
            for table in doc.tables:
                for row in table.rows:
                    row_text = " | ".join([cell.text for cell in row.cells])
                    if row_text.strip():
                        table_texts.append(row_text)

            full_text = "\n".join(paragraphs)
            if table_texts:
                full_text += "\n\n--- Tables ---\n" + "\n".join(table_texts)

            return full_text, metadata

        except Exception as e:
            raise ValueError(f"Error processing DOCX file: {e}")

    def _extract_from_email(self, file_path: str) -> tuple[str, Dict[str, Any]]:
        """Extract text from email file (.eml)"""
        with open(file_path, 'rb') as file:
            msg = BytesParser(policy=policy.default).parse(file)

        metadata = {
            "from": str(msg.get('From', '')),
            "to": str(msg.get('To', '')),
            "cc": str(msg.get('Cc', '')),
            "subject": str(msg.get('Subject', '')),
            "date": str(msg.get('Date', ''))
        }

        # Extract body
        body_parts = []

        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                if content_type == "text/plain":
                    try:
                        body = part.get_content()
                        body_parts.append(body)
                    except Exception as e:
                        print(f"Error extracting email part: {e}")
                        continue
        else:
            try:
                body = msg.get_content()
                body_parts.append(body)
            except Exception as e:
                print(f"Error extracting email body: {e}")

        # Format email
        email_text = f"""
From: {metadata['from']}
To: {metadata['to']}
Subject: {metadata['subject']}
Date: {metadata['date']}

{chr(10).join(body_parts)}
        """.strip()

        return email_text, metadata

    def _extract_from_text(self, file_path: str) -> str:
        """Extract text from plain text file"""
        encodings = ['utf-8', 'latin-1', 'cp1252']

        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as file:
                    return file.read()
            except UnicodeDecodeError:
                continue

        raise ValueError(f"Unable to decode text file with common encodings")


# Singleton instance
document_processor = DocumentProcessor()
