from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct

from parser import parse_all_pdfs
from chunker import fixed_size_chunk, heading_chunk

MODEL_NAME = "all-MiniLM-L6-v2"
model = SentenceTransformer(MODEL_NAME)

# In-memory vector database
client = QdrantClient(":memory:")

# Load PDFs and generate chunks
pages = parse_all_pdfs()

chunks_a = fixed_size_chunk(pages)
chunks_b = heading_chunk(pages)

strategies = {
    "fixed": chunks_a,
    "heading": chunks_b
}

# Ten test questions and relevant keywords
test_queries = [
    {"query": "How should medical equipment be maintained?", "keywords": ["maintenance"]},
    {"query": "How often should equipment be inspected?", "keywords": ["inspection"]},
    {"query": "What is the procedure for equipment calibration?", "keywords": ["calibration"]},
    {"query": "How do we test medical devices?", "keywords": ["testing"]},
    {"query": "What should be done when equipment breaks down?", "keywords": ["repair"]},
    {"query": "Who is responsible for medical equipment safety?", "keywords": ["responsibility"]},
    {"query": "How should equipment maintenance be documented?", "keywords": ["record"]},
    {"query": "What are the safety requirements for medical devices?", "keywords": ["safety"]},
    {"query": "How should medical equipment be cleaned?", "keywords": ["clean"]},
    {"query": "How should equipment be managed throughout its lifecycle?", "keywords": ["equipment"]},
]

results_summary = []

for strategy_name, chunks in strategies.items():

    if not chunks:
        print(f"No chunks available for {strategy_name}")
        continue

    collection_name = strategy_name

    client.create_collection(
        collection_name=collection_name,
        vectors_config=VectorParams(
            size=384,
            distance=Distance.COSINE
        )
    )

    vectors = model.encode([chunk["text"] for chunk in chunks])

    points = []

    for i, chunk in enumerate(chunks):
        points.append(
            PointStruct(
                id=i,
                vector=vectors[i].tolist(),
                payload=chunk
            )
        )

    client.upsert(
        collection_name=collection_name,
        points=points
    )

    hits = 0

    for test in test_queries:

        query_vector = model.encode(test["query"]).tolist()

        retrieved = client.query_points(
            collection_name=collection_name,
            query=query_vector,
            limit=3
        ).points

        retrieved_texts = [
            result.payload["text"].lower()
            for result in retrieved
        ]

        # Simple keyword-based relevance check
        hit = any(
            keyword.lower() in text
            for keyword in test["keywords"]
            for text in retrieved_texts
        )

        if hit:
            hits += 1

    hit_rate = hits / len(test_queries)
    avg_chunk_size = sum(len(chunk["text"]) for chunk in chunks) / len(chunks)

    results_summary.append({
        "strategy": strategy_name,
        "total_chunks": len(chunks),
        "avg_chunk_size": round(avg_chunk_size),
        "hits": hits,
        "hit_rate": round(hit_rate * 100, 2)
    })

# Display results
print("\n" + "=" * 65)
print("                 CHUNKING STRATEGY COMPARISON")
print("=" * 65)

for result in results_summary:
    print(f"\nStrategy: {result['strategy']}")
    print(f"Total chunks: {result['total_chunks']}")
    print(f"Average chunk size: {result['avg_chunk_size']} characters")
    print(f"Hits: {result['hits']}/10")
    print(f"Hit Rate@3: {result['hit_rate']}%")

# Generate comparison markdown
with open("comparison.md", "w", encoding="utf-8") as file:

    file.write("# Chunking Strategy Comparison\n\n")

    file.write("| Strategy | Total Chunks | Avg Chunk Size | Hits | Hit Rate@3 |\n")
    file.write("|---|---:|---:|---:|---:|\n")

    for result in results_summary:
        file.write(
            f"| {result['strategy']} | "
            f"{result['total_chunks']} | "
            f"{result['avg_chunk_size']} | "
            f"{result['hits']}/10 | "
            f"{result['hit_rate']}% |\n"
        )

print("\nComparison saved to comparison.md")