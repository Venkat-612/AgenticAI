from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List, Dict, Any, Optional

import pandas as pd
from sentence_transformers import SentenceTransformer
import numpy as np
try:
	import faiss  # type: ignore
	_HAS_FAISS = True
except Exception:
	_HAS_FAISS = False
from sklearn.neighbors import NearestNeighbors

from utils.config import DATA_DIR, VECTOR_DIR, EMBEDDING_MODEL


@dataclass
class Document:

	id: str
	text: str
	metadata: Dict[str, Any]


class SimpleFaissStore:

	def __init__(self, index_path: Path, model_name: str = EMBEDDING_MODEL) -> None:
		self.index_path = Path(index_path)
		self.model = SentenceTransformer(model_name)
		self.dim = self.model.get_sentence_embedding_dimension()
		self.docs: List[Document] = []
		self._backend: str = "faiss" if _HAS_FAISS else "sklearn"
		# Initialize backend
		if self._backend == "faiss":
			self.index = faiss.IndexFlatIP(self.dim)  # type: ignore[attr-defined]
			self._embeddings: Optional[np.ndarray] = None
		else:
			self.index = NearestNeighbors(n_neighbors=5, metric="cosine")
			self._embeddings = np.zeros((0, self.dim), dtype="float32")

	def _normalize(self, vecs: np.ndarray) -> np.ndarray:
		# Normalize to unit length for cosine similarity via inner product
		norms = np.linalg.norm(vecs, axis=1, keepdims=True) + 1e-10
		return vecs / norms

	def add(self, documents: List[Document]) -> None:
		embs = self.model.encode([d.text for d in documents], convert_to_numpy=True)
		embs = self._normalize(embs.astype("float32"))
		if self._backend == "faiss":
			self.index.add(embs)  # type: ignore[union-attr]
		else:
			# append and refit
			if self._embeddings is None or self._embeddings.size == 0:
				self._embeddings = embs
			else:
				self._embeddings = np.vstack([self._embeddings, embs])
			# fit NN index
			self.index.fit(self._embeddings)  # type: ignore[union-attr]
		self.docs.extend(documents)

	def search(self, query: str, top_k: int) -> List[Document]:
		q = self.model.encode([query], convert_to_numpy=True)
		q = self._normalize(q.astype("float32"))
		results: List[Document] = []
		if self._backend == "faiss":
			dists, idxs = self.index.search(q, top_k)  # type: ignore[union-attr]
			for i in idxs[0]:
				if 0 <= i < len(self.docs):
					results.append(self.docs[i])
		else:
			if self._embeddings is None or self._embeddings.size == 0:
				return []
			# kneighbors returns distances; lower is better for cosine metric
			dists, idxs = self.index.kneighbors(q, n_neighbors=min(top_k, len(self.docs)))  # type: ignore[union-attr]
			for i in idxs[0]:
				if 0 <= i < len(self.docs):
					results.append(self.docs[i])
		return results

	def save(self) -> None:
		self.index_path.parent.mkdir(parents=True, exist_ok=True)
		# Persist index
		if self._backend == "faiss":
			faiss.write_index(self.index, str(self.index_path))  # type: ignore[union-attr]
		else:
			# save embeddings for sklearn backend
			emb_path = self.index_path.with_suffix(".npy")
			if self._embeddings is not None:
				np.save(emb_path, self._embeddings)
		# Persist minimal metadata alongside
		meta_path = self.index_path.with_suffix(".meta.csv")
		pd.DataFrame([
			{"id": d.id, "text": d.text, **d.metadata} for d in self.docs
		]).to_csv(meta_path, index=False)

	def load(self) -> None:
		if self._backend == "faiss":
			if not self.index_path.exists():
				return
			self.index = faiss.read_index(str(self.index_path))  # type: ignore[assignment]
		else:
			emb_path = self.index_path.with_suffix(".npy")
			if not emb_path.exists():
				return
			self._embeddings = np.load(emb_path).astype("float32")
			if self._embeddings.size > 0:
				self.index.fit(self._embeddings)  # type: ignore[union-attr]
		meta_path = self.index_path.with_suffix(".meta.csv")
		if meta_path.exists():
			df = pd.read_csv(meta_path)
			self.docs = [
				Document(id=str(r["id"]), text=str(r["text"]), metadata={k: r[k] for k in df.columns if k not in ("id", "text")})
				for _, r in df.iterrows()
			]


def build_corpus() -> List[Document]:
	# Students
	students = pd.read_csv(DATA_DIR / "students.csv")
	student_docs: List[Document] = []
	for _, r in students.iterrows():
		text = (
			f"Student {r['name']} ({r['roll_no']}) in {r['department']} with GPA {r['gpa']}. "
			f"Skills: {r['skills']}. Interests: {r['interests']}. "
			f"Extracurriculars: {r['extracurriculars']}. Achievements: {r['achievements']}. "
			f"Graduation year: {r['graduation_year']}."
		)
		student_docs.append(Document(id=str(r["roll_no"]), text=text, metadata={"type": "student", **r.to_dict()}))

	# Employment
	emp = pd.read_csv(DATA_DIR / "employment_stats.csv")
	emp_docs: List[Document] = []
	for _, r in emp.iterrows():
		text = (
			f"Employment stats for {r['department']} - {r['role']}: "
			f"employment rate {r['employment_rate']}, median CTC {r['median_ctc_lpa']} LPA in {r['year']}, demand {r['demand_level']}."
		)
		emp_docs.append(Document(id=f"emp-{_}", text=text, metadata={"type": "employment", **r.to_dict()}))

	# Scholarships
	sch = pd.read_csv(DATA_DIR / "scholarships.csv")
	sch_docs: List[Document] = []
	for _, r in sch.iterrows():
		text = (
			f"Scholarship in {r['category']}: {r['program']} for {r['eligibility']}. "
			f"Benefits: {r['benefits']}. Link: {r['link']}."
		)
		sch_docs.append(Document(id=f"sch-{_}", text=text, metadata={"type": "scholarship", **r.to_dict()}))

	# Events
	ev = pd.read_csv(DATA_DIR / "events.csv")
	ev_docs: List[Document] = []
	for _, r in ev.iterrows():
		text = (
			f"Event {r['event']} ({r['category']}) level {r['level']} usually held in {r['months']}. "
			f"More: {r['link']}."
		)
		ev_docs.append(Document(id=f"evt-{_}", text=text, metadata={"type": "event", **r.to_dict()}))

	return student_docs + emp_docs + sch_docs + ev_docs


def build_or_load_store() -> SimpleFaissStore:
	index_path = VECTOR_DIR / "corpus.faiss"
	store = SimpleFaissStore(index_path=index_path)
	if index_path.exists() and index_path.with_suffix(".meta.csv").exists():
		store.load()
		return store
	# Build
	docs = build_corpus()
	store.add(docs)
	store.save()
	return store

