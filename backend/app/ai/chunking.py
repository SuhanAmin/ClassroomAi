from typing import List


def chunk_text(
    text: str,
    chunk_size: int = 512,
    chunk_overlap: int = 50,
    separator: str = "\n\n",
) -> List[dict]:
    """
    Split text into overlapping chunks, preserving paragraph boundaries.
    Returns list of {text, index, start_char, end_char}.
    """
    if not text or not text.strip():
        return []

    # First try splitting by paragraphs
    paragraphs = text.split(separator)
    chunks = []
    current_chunk = ""
    current_start = 0
    char_pos = 0

    for para in paragraphs:
        para = para.strip()
        if not para:
            char_pos += len(separator)
            continue

        # If adding this paragraph exceeds chunk_size, finalize current chunk
        if current_chunk and len(current_chunk) + len(para) + len(separator) > chunk_size:
            chunks.append({
                "text": current_chunk.strip(),
                "index": len(chunks),
                "start_char": current_start,
                "end_char": char_pos,
            })

            # Overlap: take the last `chunk_overlap` characters
            overlap_text = current_chunk[-chunk_overlap:] if len(current_chunk) > chunk_overlap else current_chunk
            current_chunk = overlap_text + separator + para
            current_start = max(0, char_pos - chunk_overlap)
        else:
            if current_chunk:
                current_chunk += separator + para
            else:
                current_chunk = para
                current_start = char_pos

        char_pos += len(para) + len(separator)

    # Don't forget the last chunk
    if current_chunk.strip():
        chunks.append({
            "text": current_chunk.strip(),
            "index": len(chunks),
            "start_char": current_start,
            "end_char": char_pos,
        })

    # If no paragraphs worked (single block of text), do simple character splitting
    if not chunks and text.strip():
        words = text.split()
        current = ""
        for word in words:
            if len(current) + len(word) + 1 > chunk_size:
                chunks.append({
                    "text": current.strip(),
                    "index": len(chunks),
                    "start_char": 0,
                    "end_char": 0,
                })
                # Overlap
                overlap_words = current.split()[-10:]  # Last 10 words as overlap
                current = " ".join(overlap_words) + " " + word
            else:
                current = current + " " + word if current else word

        if current.strip():
            chunks.append({
                "text": current.strip(),
                "index": len(chunks),
                "start_char": 0,
                "end_char": 0,
            })

    return chunks
