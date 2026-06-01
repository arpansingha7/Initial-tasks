import os
import fitz  # PyMuPDF
import docx  # python-docx

def load_txt(file_path: str) -> str:
    """Loads plain text from a .txt file."""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()

def load_docx(file_path: str) -> str:
    """Loads text content from a .docx file, including paragraphs and tables."""
    doc = docx.Document(file_path)
    full_text = []
    
    # Extract paragraph texts
    for para in doc.paragraphs:
        if para.text.strip():
            full_text.append(para.text)
            
    # Extract table texts (essential for tables like the pricing tiers)
    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join([cell.text.strip() for cell in row.cells if cell.text.strip()])
            if row_text:
                full_text.append(row_text)
                
    return "\n\n".join(full_text)

def load_pdf(file_path: str) -> list:
    """
    Loads text content from a .pdf file, page by page.
    Returns a list of dictionaries: [{"page": page_num, "text": text}]
    """
    pages_content = []
    doc = fitz.open(file_path)
    for page_idx, page in enumerate(doc):
        text = page.get_text()
        if text.strip():
            pages_content.append({
                "page": page_idx + 1,
                "text": text.strip()
            })
    return pages_content

def semantic_chunker(text: str, source_doc: str, target_words: int = 250, overlap_words: int = 50) -> list:
    """
    Splits document text into semantic chunks based on paragraph and sentence boundaries.
    Ensures that chunks preserve complete sentences and don't break abruptly.
    Target size: 250 words (~300 tokens). Overlap size: 50 words (~50 tokens).
    Returns list of {"chunk_id": str, "text": str, "source_doc": str, "page_number": int}.
    """
    # Normalize path to basename for cleaner sources
    doc_name = os.path.basename(source_doc)
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    
    chunks = []
    current_words = []
    chunk_index = 1
    
    for paragraph in paragraphs:
        para_words = paragraph.split()
        if not para_words:
            continue
            
        # If adding this paragraph exceeds target words and we already have words
        if len(current_words) + len(para_words) > target_words and current_words:
            # Create a chunk from current words
            chunk_text = " ".join(current_words)
            chunks.append({
                "chunk_id": f"{doc_name}_chunk_{chunk_index}",
                "text": chunk_text,
                "source_doc": doc_name,
                "page_number": 1  # Default for single page documents
            })
            chunk_index += 1
            
            # Retain overlap words
            if len(current_words) > overlap_words:
                current_words = current_words[-overlap_words:]
            else:
                current_words = []
                
        current_words.extend(para_words)
        
    # Append the last chunk if remaining
    if current_words:
        chunk_text = " ".join(current_words)
        chunks.append({
            "chunk_id": f"{doc_name}_chunk_{chunk_index}",
            "text": chunk_text,
            "source_doc": doc_name,
            "page_number": 1
        })
        
    return chunks

def load_document(file_path: str) -> list:
    """
    Loads and chunks a document from a given file path.
    Handles .txt, .docx, and .pdf files.
    Returns a list of chunks: [{"chunk_id": str, "text": str, "source_doc": str, "page_number": int}]
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
        
    ext = os.path.splitext(file_path)[1].lower()
    doc_name = os.path.basename(file_path)
    
    if ext == ".txt":
        text = load_txt(file_path)
        return semantic_chunker(text, file_path)
        
    elif ext == ".docx":
        text = load_docx(file_path)
        return semantic_chunker(text, file_path)
        
    elif ext == ".pdf":
        pages_content = load_pdf(file_path)
        all_chunks = []
        chunk_index = 1
        
        for p in pages_content:
            page_num = p["page"]
            text = p["text"]
            # Chunk page content
            page_chunks = semantic_chunker(text, file_path)
            for idx, ch in enumerate(page_chunks):
                ch["chunk_id"] = f"{doc_name}_p{page_num}_chunk_{chunk_index}"
                ch["page_number"] = page_num
                all_chunks.append(ch)
                chunk_index += 1
                
        return all_chunks
        
    else:
        raise ValueError(f"Unsupported document format: {ext}")
