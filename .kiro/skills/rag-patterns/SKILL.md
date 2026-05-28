---
name: "RAG Patterns"
version: "1.0.0"
description: "Document chunking, embedding strategies, vector databases (Pinecone, Weaviate, pgvector), retrieval optimization, and reranking"
tags:
  - rag
  - retrieval-augmented-generation
  - embeddings
  - vector-database
  - chunking
  - reranking
---

# RAG Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Budujesz system Retrieval-Augmented Generation (RAG)
- Projektujesz strategię chunkingu dokumentów
- Wybierasz i konfigurujesz embedding model
- Integrujesz vector database (Pinecone, Weaviate, pgvector, Chroma, Qdrant)
- Optymalizujesz retrieval quality (recall, precision, relevance)
- Implementujesz reranking pipeline

## Instrukcje

### Document Chunking
1. Chunk size: 256-512 tokens dla precise retrieval, 512-1024 dla broader context
2. Overlap: 10-20% overlap między chunkami — zapobiega utracie kontekstu na granicach
3. Recursive splitting: split by paragraph → sentence → token — zachowaj semantyczne granice
4. Semantic chunking: użyj embedding similarity do wykrycia topic boundaries
5. Document-aware: respektuj strukturę (headers, sections, code blocks) — nie tnij w środku
6. Metadata: zachowaj source, page, section, timestamp — potrzebne do filtrowania i attribution
7. Parent-child: mały chunk do retrieval, duży parent chunk do context — best of both worlds

### Embedding Strategies
1. Model selection: OpenAI `text-embedding-3-small` (cost-effective), `text-embedding-3-large` (quality)
2. Open-source: `sentence-transformers/all-MiniLM-L6-v2` (fast), `BAAI/bge-large-en-v1.5` (quality)
3. Dimensionality: 384-1536 dims — więcej dims = lepsza jakość, ale wolniejsze search
4. Normalization: normalize embeddings do unit length dla cosine similarity
5. Batch processing: embed w batchach (100-1000), nie pojedynczo — 10-100x szybciej
6. Caching: cache embeddings — re-embedding jest kosztowne i niepotrzebne
7. Domain-specific: fine-tune embedding model na domain data dla lepszej jakości
8. Matryoshka embeddings: OpenAI v3 — truncate dimensions bez re-embedding

### Vector Databases
1. Pinecone: managed, serverless, metadata filtering, hybrid search — dobry start
2. Weaviate: open-source, GraphQL API, multi-modal, built-in vectorization
3. pgvector: PostgreSQL extension — jeśli już masz Postgres, nie dodawaj nowej DB
4. Chroma: lightweight, in-process — dobry do prototypowania i small-scale
5. Qdrant: open-source, Rust-based, fast, payload filtering, sparse vectors
6. Index types: HNSW (balanced), IVF (large scale), flat (small datasets, exact)
7. Metadata filtering: pre-filter (before ANN) vs post-filter — pre-filter jest szybszy
8. Hybrid search: combine dense (semantic) + sparse (BM25/keyword) — lepszy recall

### Retrieval Optimization
1. Query transformation: rephrase user query, generate sub-queries, HyDE (hypothetical document)
2. Multi-query: generuj 3-5 wariantów query, merge results — lepszy recall
3. Contextual compression: po retrieval, extract tylko relevantne fragmenty z chunków
4. MMR (Maximal Marginal Relevance): balance relevance vs diversity w wynikach
5. Metadata filtering: filtruj po source, date, category PRZED vector search
6. Top-K tuning: retrieve 10-20 candidates, rerank do top 3-5 dla context
7. Evaluation: hit rate, MRR, NDCG — mierz retrieval quality osobno od generation

### Reranking
1. Cross-encoder reranking: `cross-encoder/ms-marco-MiniLM-L-6-v2` — dokładniejszy niż bi-encoder
2. Cohere Rerank: managed API, łatwa integracja, dobra jakość
3. Pipeline: vector search (fast, recall) → reranker (slow, precision) → top-K do LLM
4. Lost in the middle: LLM gorzej przetwarza środek kontekstu — umieść najważniejsze na początku/końcu
5. Reciprocal Rank Fusion (RRF): merge rankings z różnych retrieval methods
6. Relevance threshold: odrzuć chunks poniżej score threshold — mniej noise w context

## Przykłady

### Chunking pipeline z LangChain
```python
from langchain.text_splitter import RecursiveCharacterTextSplitter

splitter = RecursiveCharacterTextSplitter(
    chunk_size=512,
    chunk_overlap=64,
    separators=["\n\n", "\n", ". ", " ", ""],
    length_function=lambda t: len(tiktoken.encoding_for_model("gpt-4o").encode(t)),
)

chunks = splitter.split_documents(documents)
for chunk in chunks:
    chunk.metadata["chunk_id"] = hashlib.md5(chunk.page_content.encode()).hexdigest()
```

### pgvector retrieval z reranking
```python
from sentence_transformers import CrossEncoder

# Step 1: Vector search (fast, high recall)
results = await db.execute(
    "SELECT id, content, embedding <=> $1 AS distance "
    "FROM documents ORDER BY distance LIMIT 20",
    [query_embedding]
)

# Step 2: Cross-encoder reranking (slow, high precision)
reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
pairs = [(query, r["content"]) for r in results]
scores = reranker.predict(pairs)

# Step 3: Top-K for LLM context
ranked = sorted(zip(results, scores), key=lambda x: x[1], reverse=True)
context = "\n\n".join(r["content"] for r, _ in ranked[:5])
```

### Hybrid search (dense + sparse)
```python
# Dense: semantic similarity
dense_results = vector_store.similarity_search(query, k=20)

# Sparse: BM25 keyword matching
sparse_results = bm25_index.search(query, k=20)

# Reciprocal Rank Fusion
def rrf(results_list, k=60):
    scores = {}
    for results in results_list:
        for rank, doc in enumerate(results):
            scores[doc.id] = scores.get(doc.id, 0) + 1 / (k + rank + 1)
    return sorted(scores.items(), key=lambda x: x[1], reverse=True)

fused = rrf([dense_results, sparse_results])
```

## Anty-wzorce

1. **Fixed chunk size bez overlap**: utrata kontekstu na granicach — fix: 10-20% overlap, semantic boundaries
2. **Brak metadata**: chunks bez source/page info — fix: zachowaj metadata, potrzebne do attribution
3. **Za duży top-K**: 50 chunków w context → noise, hallucinations — fix: retrieve 20, rerank do 3-5
4. **Brak reranking**: poleganie tylko na vector similarity — fix: cross-encoder reranker
5. **Embedding mismatch**: inny model do indexing i query — fix: ten sam model, ta sama normalizacja
6. **Brak evaluation**: "wydaje się że działa" — fix: mierz hit rate, MRR, NDCG na test set
7. **Monolithic chunks**: cały dokument jako jeden chunk — fix: recursive splitting, respektuj strukturę
8. **Ignorowanie hybrid search**: tylko dense retrieval — fix: combine dense + sparse (BM25) z RRF
