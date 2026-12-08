"""Markdown knowledge base with a dependency-free BM25 retriever."""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

_TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9\-\+\.]*[a-z0-9]|[a-z0-9]")
_STOPWORDS = frozenset(
    """a an and are as at be by can do does for from has have how i if in into is it its
    me my of on or our should so that the their them then there these this to us was we what
    when where which who why will with would you your""".split()
)


def tokenize(text: str) -> list[str]:
    tokens: list[str] = []
    for t in _TOKEN_RE.findall(text.lower()):
        if t not in _STOPWORDS:
            tokens.append(t)
        if "-" in t:
            tokens.extend(part for part in t.split("-") if part and part not in _STOPWORDS)
    return tokens


@dataclass
class Chunk:
    id: str
    doc_title: str
    section: str
    text: str
    source: str
    tags: list[str] = field(default_factory=list)
    audience: list[str] = field(default_factory=list)

    def citation(self) -> str:
        return f"{self.doc_title} › {self.section}" if self.section else self.doc_title


@dataclass
class SearchResult:
    chunk: Chunk
    score: float


def _parse_list(value: str) -> list[str]:
    value = value.strip().strip("[]")
    return [v.strip().strip("'\"").lower() for v in value.split(",") if v.strip()]


def _parse_front_matter(raw: str) -> tuple[dict[str, str], str]:
    if not raw.startswith("---"):
        return {}, raw
    end = raw.find("\n---", 3)
    if end == -1:
        return {}, raw
    meta: dict[str, str] = {}
    for line in raw[3:end].strip().splitlines():
        if ":" in line:
            key, val = line.split(":", 1)
            meta[key.strip().lower()] = val.strip()
    return meta, raw[end + 4 :].lstrip("\n")


def parse_markdown(raw: str, source: str) -> list[Chunk]:
    meta, body = _parse_front_matter(raw)
    title = meta.get("title", "")
    tags = _parse_list(meta.get("tags", ""))
    audience = _parse_list(meta.get("audience", "fda, fde"))

    chunks: list[Chunk] = []
    section = ""
    buf: list[str] = []

    def flush() -> None:
        text = "\n".join(buf).strip()
        if text:
            chunks.append(
                Chunk(
                    id=f"{source}#{len(chunks)}",
                    doc_title=title or source,
                    section=section,
                    text=text,
                    source=source,
                    tags=tags,
                    audience=audience,
                )
            )

    for line in body.splitlines():
        if line.startswith("# ") and not title:
            title = line[2:].strip()
            continue
        if line.startswith("## "):
            flush()
            buf = []
            section = line[3:].strip()
            continue
        buf.append(line)
    flush()
    for c in chunks:
        c.doc_title = title or source
    return chunks


class KnowledgeBase:
    k1 = 1.5
    b = 0.75

    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self._tfs: list[Counter] = []
        self._lens: list[int] = []
        df: Counter = Counter()
        for c in chunks:
            tokens = tokenize(f"{c.doc_title} {c.section} {' '.join(c.tags)} {c.text}")
            tf = Counter(tokens)
            self._tfs.append(tf)
            self._lens.append(len(tokens))
            df.update(tf.keys())
        n = max(len(chunks), 1)
        self._avg_len = (sum(self._lens) / n) if chunks else 0.0
        self._idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    @classmethod
    def from_dir(cls, path: Path) -> "KnowledgeBase":
        chunks: list[Chunk] = []
        for file in sorted(Path(path).rglob("*.md")):
            chunks.extend(parse_markdown(file.read_text(encoding="utf-8"), file.stem))
        return cls(chunks)

    @property
    def topics(self) -> list[str]:
        return sorted({c.doc_title for c in self.chunks})

    def search(self, query: str, top_k: int = 6, audience: str | None = None) -> list[SearchResult]:
        q_terms = tokenize(query)
        if not q_terms or not self.chunks:
            return []
        results: list[SearchResult] = []
        for i, chunk in enumerate(self.chunks):
            tf = self._tfs[i]
            length_norm = 1 - self.b + self.b * self._lens[i] / (self._avg_len or 1)
            score = 0.0
            for term in q_terms:
                f = tf.get(term)
                if f:
                    score += self._idf[term] * f * (self.k1 + 1) / (f + self.k1 * length_norm)
            if score <= 0:
                continue
            if audience and audience in chunk.audience:
                score *= 1.25
            results.append(SearchResult(chunk, score))
        results.sort(key=lambda r: r.score, reverse=True)
        return results[:top_k]
