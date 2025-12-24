from typing import List


def chunk_youtube_transcript(
    text: str,
    max_chars: int = 3000,
    min_chars: int = 1500,
    overlap: int = 200,
) -> List[str]:
    """
    Chunk YouTube transcript text.
    
    - Splits by full stops (.)
    - Merges sentences until max_chars
    - Avoids tiny chunks
    - Adds overlap
    """

    # Normalize spaces
    text = " ".join(text.split())

    # Split into sentences
    sentences = [s.strip() for s in text.split(".") if s.strip()]

    chunks: List[str] = []
    current_chunk = ""

    for sentence in sentences:
        sentence = sentence + "."  # add period back

        if len(current_chunk) + len(sentence) > max_chars:
            if len(current_chunk) >= min_chars:
                chunks.append(current_chunk.strip())

                # 🔁 overlap handling
                if overlap > 0:
                    current_chunk = current_chunk[-overlap:] + " " + sentence
                else:
                    current_chunk = sentence
            else:
                # force merge if chunk too small
                current_chunk += " " + sentence
        else:
            if current_chunk:
                current_chunk += " " + sentence
            else:
                current_chunk = sentence

    # Add final chunk
    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks
