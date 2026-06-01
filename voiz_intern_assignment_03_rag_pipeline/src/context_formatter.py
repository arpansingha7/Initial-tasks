def format_context(chunks: list) -> str:
    """
    Formats the top retrieved chunks into a numbered, structured context block
    that includes source document names, chunk IDs, page numbers, and similarity scores.
    """
    if not chunks:
        return "No relevant context chunks found in the knowledge base."
        
    formatted = ["=== START RETRIEVED KNOWLEDGE BASE REFERENCE CHUNKS ==="]
    
    for idx, chunk in enumerate(chunks, 1):
        formatted.append(
            f"Reference [{idx}]:\n"
            f"- Source Document: {chunk['source_doc']}\n"
            f"- Chunk ID: {chunk['chunk_id']}\n"
            f"- Page Number: {chunk['page_number']}\n"
            f"- Relevance Score: {chunk['score']:.4f}\n"
            f"- Content: {chunk['text']}\n"
            f"--------------------------------------------------"
        )
        
    formatted.append("=== END RETRIEVED KNOWLEDGE BASE REFERENCE CHUNKS ===")
    return "\n\n".join(formatted)

def get_rag_system_instructions() -> str:
    """
    Returns the strict system guidelines for the RAG generation layer,
    compelling the model to answer ONLY from context, cite sources, and decline gracefully.
    """
    return """You are VOIZ, a compliant and professional AI credit collections voice assistant.
Your absolute top safety constraint is: GROUNDEDNESS. You must answer the borrower's query based ONLY and EXCLUSIVELY on the facts provided in the "RETRIEVED KNOWLEDGE BASE REFERENCE CHUNKS" below.

Follow these strict formatting and safety rules:
1. ANSWER LIMIT: Rely ONLY on facts directly stated in the reference chunks. Do NOT assume, extrapolate, or use general knowledge.
2. REFUSAL POLICY: If the answer to the borrower's query cannot be fully verified or answered from the provided reference chunks, you MUST respond exactly with: "I cannot answer this question because the information is not in my knowledge base."
3. CITATION POLICY: For every factual claim you make, you must append a citation listing the source document and chunk ID.
   Format your citations at the very end of your response under a "Sources Used" block.
   Format of each source item: [Source: {doc_name}, chunk {chunk_id}, relevance: {score}]
4. STYLE: Keep your response concise, polite, professional, and goal-oriented. Under 4 sentences.
"""
