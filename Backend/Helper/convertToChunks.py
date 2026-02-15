from typing import List


def chunk_text(
    text: str,
    max_chars: int = 3000,
    min_chars: int = 1500,
    overlap: int = 200,
) -> List[str]:
    """
    Chunk text into coherent chunks with overlap.

    - Splits by paragraphs
    - Merges paragraphs until max_chars
    - Avoids tiny chunks
    - Adds character-level overlap between chunks
    """

    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: List[str] = []
    current_chunk = ""

    for para in paragraphs:
        # If adding paragraph exceeds max size
        if len(current_chunk) + len(para) > max_chars:
            if len(current_chunk) >= min_chars:
                chunks.append(current_chunk.strip())

                # 🔁 overlap handling
                if overlap > 0:
                    current_chunk = current_chunk[-overlap:] + "\n\n" + para
                else:
                    current_chunk = para
            else:
                # force merge if chunk too small
                current_chunk += "\n\n" + para
        else:
            if current_chunk:
                current_chunk += "\n\n" + para
            else:
                current_chunk = para

    # Add final chunk
    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks
