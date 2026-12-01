from parser import parse_all_pdfs
from chunker import fixed_size_chunk, heading_chunk


pages = parse_all_pdfs()

chunks_a = fixed_size_chunk(pages)
chunks_b = heading_chunk(pages)

print("\n--- Chunking Results ---")
print(f"Pages extracted: {len(pages)}")
print(f"Strategy A (Fixed): {len(chunks_a)} chunks")
print(f"Strategy B (Heading): {len(chunks_b)} chunks")

print("\n--- Strategy A Sample ---")
print(chunks_a[0]["text"][:500] if chunks_a else "No chunks generated")

print("\n--- Strategy B Sample ---")
print(chunks_b[0]["text"][:500] if chunks_b else "No chunks generated")