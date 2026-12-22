#!/usr/bin/env python3
"""Retrieval Q&A over a folder of documents — stdlib TF-IDF, cited answers.

Honest scope: this is *extractive retrieval*, not a generative chatbot.
It finds the most relevant passages and quotes the best-matching sentence
with a source citation, so answers can be verified. The retriever is the
same first stage a RAG system uses; an LLM answer layer can be added on
top of ``search()`` results later without changing the indexing code.
"""
from __future__ import annotations

import argparse
import math
import re
import sys
from collections import Counter
from pathlib import Path

STOP = set("a an and are as at be by for from how in is it of on or that the "
           "this to was what when where which who why with do does can i".split())
TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    return [t for t in TOKEN_RE.findall(text.lower()) if t not in STOP and len(t) > 2]


def chunk_text(text: str, size: int = 60, overlap: int = 15) -> list[str]:
    """Word-window chunking with overlap so answers aren't split at edges."""
    words = text.split()
    if len(words) <= size:
        return [" ".join(words)] if words else []
    step = max(size - overlap, 1)
    return [" ".join(words[i:i + size]) for i in range(0, len(words), step)]


class TfidfIndex:
    def __init__(self) -> None:
        self.chunks: list[dict] = []          # {source, text, tf}
        self.idf: dict[str, float] = {}

    def add_document(self, source: str, text: str) -> None:
        for chunk in chunk_text(text):
            tokens = tokenize(chunk)
            if tokens:
                self.chunks.append({"source": source, "text": chunk,
                                    "tf": Counter(tokens)})

    def build(self) -> None:
        n = len(self.chunks) or 1
        df = Counter()
        for c in self.chunks:
            df.update(c["tf"].keys())
        self.idf = {t: math.log((n + 1) / (d + 1)) + 1 for t, d in df.items()}

    def _vector(self, tf: Counter) -> dict[str, float]:
        return {t: (1 + math.log(c)) * self.idf.get(t, 1.0) for t, c in tf.items()}

    def search(self, query: str, top_k: int = 3) -> list[dict]:
        qvec = self._vector(Counter(tokenize(query)))
        qnorm = math.sqrt(sum(v * v for v in qvec.values())) or 1.0
        scored = []
        for c in self.chunks:
            vec = self._vector(c["tf"])
            dot = sum(qvec.get(t, 0.0) * v for t, v in vec.items())
            norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
            score = dot / (qnorm * norm)
            if score > 0:
                scored.append({"source": c["source"], "text": c["text"],
                               "score": round(score, 4)})
        return sorted(scored, key=lambda r: -r["score"])[:top_k]


def answer(index: TfidfIndex, question: str) -> dict:
    hits = index.search(question)
    if not hits:
        return {"answer": "No relevant passage found in the documents.",
                "citations": []}
    qterms = set(tokenize(question))
    sentences = re.split(r"(?<=[.!?])\s+", hits[0]["text"])
    best = max(sentences, key=lambda s: len(qterms & set(tokenize(s))))
    return {
        "answer": best.strip(),
        "citations": [{"source": h["source"], "score": h["score"]} for h in hits],
    }


def load_index(docs_dir: Path) -> TfidfIndex:
    index = TfidfIndex()
    for path in sorted(docs_dir.rglob("*")):
        if path.suffix.lower() in {".txt", ".md"} and path.is_file():
            index.add_document(path.name, path.read_text(encoding="utf-8"))
    index.build()
    return index


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("question")
    p.add_argument("--docs", type=Path, default=Path(__file__).parent / "data" / "docs")
    args = p.parse_args(argv)
    result = answer(load_index(args.docs), args.question)
    print(result["answer"])
    for c in result["citations"]:
        print(f"  [{c['source']}] relevance={c['score']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
