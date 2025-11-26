import os
import json
from typing import Dict, List

async def parse_document(file_path: str) -> Dict[str, any]:
    """Parse a document and return chunks"""
    ext = os.path.splitext(file_path)[1].lower()
    filename = os.path.basename(file_path)
    content = ""
    
    try:
        if ext == '.pdf':
            import asyncio
            # Use pypdf (formerly PyPDF2) for PDF parsing
            try:
                from pypdf import PdfReader
            except ImportError:
                try:
                    import PyPDF2
                    PdfReader = PyPDF2.PdfReader
                except ImportError:
                    raise ImportError("No PDF parsing library found. Install pypdf: pip install pypdf")
            
            # PDF parsing is synchronous, run in executor
            def parse_pdf(file_path):
                with open(file_path, 'rb') as f:
                    pdf_reader = PdfReader(f)
                    content = ""
                    for page in pdf_reader.pages:
                        content += page.extract_text() + "\n"
                return content
            
            loop = asyncio.get_event_loop()
            content = await loop.run_in_executor(None, parse_pdf, file_path)
        elif ext in ['.md', '.txt']:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        elif ext == '.json':
            with open(file_path, 'r', encoding='utf-8') as f:
                json_data = json.load(f)
                content = json.dumps(json_data, indent=2)
        elif ext in ['.html', '.htm']:
            with open(file_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
                # Better HTML text extraction using BeautifulSoup
                try:
                    from bs4 import BeautifulSoup
                    soup = BeautifulSoup(html_content, 'html.parser')
                    content = soup.get_text(separator=' ', strip=True)
                except ImportError:
                    # Fallback to regex if BeautifulSoup not available
                    import re
                    content = re.sub(r'<[^>]+>', ' ', html_content)
                    content = re.sub(r'\s+', ' ', content).strip()
        else:
            raise ValueError(f"Unsupported file type: {ext}")
        
        chunks = chunk_text(content, filename)
        
        return {
            "filename": filename,
            "content": content,
            "chunks": chunks
        }
    except Exception as error:
        raise Exception(f"Failed to parse document {filename}: {error}")

def chunk_text(text: str, filename: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
    """Split text into overlapping chunks"""
    chunks = []
    start = 0
    
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk = text[start:end]
        
        # Try to break at sentence boundaries
        if end < len(text):
            last_period = chunk.rfind('.')
            last_newline = chunk.rfind('\n')
            break_point = max(last_period, last_newline)
            
            if break_point > chunk_size * 0.5:
                chunk = text[start:start + break_point + 1]
                start = start + break_point + 1 - overlap
            else:
                start = end - overlap
        else:
            start = end
        
        # Add metadata to chunk
        chunk = f"[Source: {filename}]\n{chunk}"
        chunks.append(chunk.strip())
    
    return [chunk for chunk in chunks if chunk]

