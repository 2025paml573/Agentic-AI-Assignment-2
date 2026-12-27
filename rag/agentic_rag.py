"""
Agentic RAG Module:
1. Chooses a source (release_policy, change_history, incidents)
2. Grades retrieved results for relevance
3. Rewrites weak queries automatically (bounded retry)
4. Cites sources or explicitly states 'I do not know'
"""
from data.knowledge_base import RAG_DOCUMENTS

class AgenticRAG:
    def __init__(self, max_rewrites: int = 1):
        self.max_rewrites = max_rewrites

    def choose_source(self, query: str) -> str:
        q = query.lower()
        if any(k in q for k in ["policy", "freeze", "scanner", "cve", "rollback", "threshold", "gate"]):
            return "release_policy"
        elif any(k in q for k in ["incident", "outage", "error", "failed", "bug"]):
            return "incidents"
        return "change_history"

    def _retrieve(self, query: str, source: str) -> list:
        tokens = {w for w in query.lower().split() if len(w) > 3}
        scored = []
        for doc in RAG_DOCUMENTS:
            if doc["source"] != source:
                continue
            text = (doc["title"] + " " + doc["content"]).lower()
            hits = sum(1 for t in tokens if t in text)
            if hits > 0:
                scored.append((hits, doc))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [doc for _, doc in scored]

    def _grade(self, docs: list) -> str:
        return "STRONG" if len(docs) >= 1 else "WEAK"

    def _rewrite_query(self, query: str, service: str) -> str:
        return f"{query} {service} rollback policy freeze scanner"

    def query(self, user_query: str, service: str = "") -> dict:
        source = self.choose_source(user_query)
        docs = self._retrieve(user_query, source)
        grade = self._grade(docs)
        rewritten = None
        attempts = 1

        # Rewrite weak query (bounded)
        if grade == "WEAK" and attempts <= self.max_rewrites:
            attempts += 1
            rewritten = self._rewrite_query(user_query, service)
            docs = self._retrieve(rewritten, source)
            grade = self._grade(docs)

        if not docs:
            return {
                "source_chosen": source,
                "original_query": user_query,
                "rewritten_query": rewritten,
                "grade": "WEAK",
                "answer": "I do not know — no matching evidence found in the knowledge base.",
                "citations": []
            }

        citations = [f"[{d['id']}] {d['title']}" for d in docs]
        summary = " | ".join(d["content"] for d in docs)
        return {
            "source_chosen": source,
            "original_query": user_query,
            "rewritten_query": rewritten,
            "grade": grade,
            "answer": summary,
            "citations": citations
        }
