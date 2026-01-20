"""
Knowledge Base Search Service

Implements hybrid search using:
- Sentence embeddings (semantic similarity) when available
- TF-IDF fallback (lexical similarity) for lightweight deployment
- Result ranking and deduplication

The KB serves as the first line of resolution before creating tickets.

Author: Legend-Raj
GitHub: https://github.com/Legend-Raj
Project: ResolveIQ - AI-Powered Helpdesk System
"""
import json
import re
import math
import numpy as np
from typing import List, Dict, Tuple, Optional
from collections import Counter
from dataclasses import dataclass

from ..config import settings


@dataclass
class KBMatch:
    """Knowledge base search result"""
    kb_id: str
    title: str
    content: str
    similarity_score: float
    tags: List[str]


class KnowledgeBaseService:
    """Knowledge base search and retrieval engine"""
    
    def __init__(self):
        self.kb_entries: List[Dict] = []
        self.kb_texts: List[str] = []
        self.kb_titles: List[str] = []
        self.use_embeddings = False
        self.embed_model = None
        self.kb_embeddings = None
        
        # TF-IDF fallback
        self.kb_tfidf = []
        self.kb_norms = []
        self.idf = {}
        
        self._load_knowledge_base()
        self._initialize_search_engine()
    
    def _load_knowledge_base(self):
        """Load and normalize knowledge base from JSON"""
        try:
            with open(settings.KB_PATH, "r", encoding="utf-8") as f:
                raw_kb = json.load(f)
        except FileNotFoundError:
            print(f"Warning: Knowledge base not found at {settings.KB_PATH}")
            raw_kb = []
        
        # Normalize and deduplicate
        seen_titles = set()
        for item in raw_kb:
            title = (item.get("title") or "").strip()
            if not title or title.lower() in seen_titles:
                continue
            
            seen_titles.add(title.lower())
            
            # Normalize content (remove duplicate lines)
            content = (item.get("content") or "").strip()
            lines = content.splitlines()
            if lines:
                normalized_lines = [lines[0]]
                for line in lines[1:]:
                    if line.strip() != normalized_lines[-1].strip():
                        normalized_lines.append(line)
                content = "\n".join(normalized_lines).strip()
            
            self.kb_entries.append({
                "id": item.get("id"),
                "title": title,
                "content": content,
                "tags": item.get("tags", [])
            })
            
            self.kb_texts.append(content)
            self.kb_titles.append(title)
    
    def _initialize_search_engine(self):
        """Initialize search engine (embeddings or TF-IDF fallback)"""
        # Try to use sentence transformers
        try:
            from sentence_transformers import SentenceTransformer
            self.embed_model = SentenceTransformer(settings.EMBED_MODEL_NAME)
            self.kb_embeddings = self.embed_model.encode(self.kb_texts, convert_to_numpy=True)
            # Normalize embeddings for cosine similarity
            self.kb_embeddings = self.kb_embeddings / np.linalg.norm(
                self.kb_embeddings, axis=1, keepdims=True
            )
            self.use_embeddings = True
            print("✓ Knowledge base using semantic embeddings")
        except Exception as e:
            print(f"Note: Embeddings unavailable, using TF-IDF fallback: {e}")
            self._build_tfidf_index()
    
    def _build_tfidf_index(self):
        """Build TF-IDF index for keyword-based search"""
        def tokenize(text: str) -> List[str]:
            return re.findall(r"\w+", text.lower())
        
        N = len(self.kb_texts)
        if N == 0:
            return
        
        # Calculate document frequency
        df = Counter()
        kb_tokens = []
        for doc in self.kb_texts:
            tokens = tokenize(doc)
            kb_tokens.append(tokens)
            for token in set(tokens):
                df[token] += 1
        
        # Calculate IDF
        self.idf = {
            token: math.log((N + 1) / (df[token] + 1)) + 1
            for token in df
        }
        
        # Build TF-IDF vectors
        for tokens in kb_tokens:
            tf = Counter(tokens)
            vec = {}
            for token, freq in tf.items():
                vec[token] = (freq / len(tokens)) * self.idf.get(token, math.log(N + 1))
            self.kb_tfidf.append(vec)
            norm = math.sqrt(sum(v * v for v in vec.values())) if vec else 1.0
            self.kb_norms.append(norm)
        
        print("✓ Knowledge base using TF-IDF search")
    
    def search(self, query: str, top_k: int = 3) -> List[KBMatch]:
        """
        Search knowledge base for relevant entries
        
        Args:
            query: User question/query
            top_k: Number of top results to return
            
        Returns:
            List of KBMatch results, sorted by relevance
        """
        if not self.kb_entries:
            return []
        
        if self.use_embeddings:
            scores = self._search_embeddings(query)
        else:
            scores = self._search_tfidf(query)
        
        # Get top k results
        top_indices = np.argsort(scores)[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            if scores[idx] > 0.1:  # Minimum relevance threshold
                results.append(KBMatch(
                    kb_id=self.kb_entries[idx]["id"],
                    title=self.kb_entries[idx]["title"],
                    content=self.kb_entries[idx]["content"],
                    similarity_score=float(scores[idx]),
                    tags=self.kb_entries[idx]["tags"]
                ))
        
        return results
    
    def _search_embeddings(self, query: str) -> np.ndarray:
        """Search using semantic embeddings"""
        query_emb = self.embed_model.encode([query], convert_to_numpy=True)
        query_emb = query_emb / np.linalg.norm(query_emb, axis=1, keepdims=True)
        similarities = (self.kb_embeddings @ query_emb.T).squeeze()
        return similarities
    
    def _search_tfidf(self, query: str) -> np.ndarray:
        """Search using TF-IDF"""
        def tokenize(text: str) -> List[str]:
            return re.findall(r"\w+", text.lower())
        
        query_tokens = tokenize(query)
        query_tf = Counter(query_tokens)
        query_vec = {}
        for token, freq in query_tf.items():
            query_vec[token] = (freq / len(query_tokens)) * self.idf.get(
                token, math.log(len(self.kb_texts) + 1)
            )
        
        query_norm = math.sqrt(sum(v * v for v in query_vec.values())) if query_vec else 1.0
        
        # Calculate cosine similarity
        similarities = []
        for i, kb_vec in enumerate(self.kb_tfidf):
            dot_product = sum(query_vec.get(token, 0) * val for token, val in kb_vec.items())
            denom = query_norm * self.kb_norms[i] if query_norm and self.kb_norms[i] else 1.0
            similarities.append(dot_product / denom)
        
        return np.array(similarities)
    
    def get_best_match(self, query: str, threshold: float = None) -> Optional[KBMatch]:
        """
        Get single best match if above threshold
        
        Args:
            query: User question
            threshold: Minimum similarity score (default from settings)
            
        Returns:
            Best KBMatch if above threshold, else None
        """
        if threshold is None:
            threshold = settings.SIMILARITY_THRESHOLD
        
        results = self.search(query, top_k=1)
        if results and results[0].similarity_score >= threshold:
            return results[0]
        
        return None

