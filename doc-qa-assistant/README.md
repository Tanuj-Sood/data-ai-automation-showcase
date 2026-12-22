# Document Q&A Assistant

**Problem:** The answer exists — in a policy doc, handbook or help article —
but nobody can find it, so support tickets and Slack questions pile up.

**What it does:** Indexes a folder of `.txt`/`.md` documents with a from-scratch
**TF-IDF retriever** (chunking with overlap, cosine similarity), then answers
questions **extractively**: it quotes the best-matching sentence and cites the
source document with a relevance score, so every answer is verifiable.

## Honest design note

This is **retrieval, not a generative chatbot** — deliberately. It never
hallucinates an answer; if nothing relevant is found, it says so. This
retriever is exactly stage one of a RAG system: an LLM answer layer can be
added on top of `search()` results later (with the same citations) without
changing the indexing code.

## Run

```bash
python3 qa.py "How many days do I have to request a refund?"
# Customers may request a full refund within 30 days of delivery ...
#   [refund-policy.txt] relevance=0....
python3 qa.py "How long does express delivery take?" --docs data/docs
```

## Skills demonstrated

Information retrieval (TF-IDF, cosine similarity, chunking) · RAG architecture
foundations · citation/grounding design · Python (stdlib, no dependencies).

**Client mapping:** "Build a Q&A assistant over our internal documents."
