// FAISS / Qdrant PATTERN, local and testable. FAISS is a MIT library for
// similarity search; Qdrant is an Apache-2.0 vector database. Neither is
// installed or run by this file: this is the same interface shape (add points
// with a vector + payload, search by cosine similarity, filter by payload)
// so a later step can swap the local store for FAISS or a Qdrant collection
// without rewriting callers. Use case here: find a look, pose, or animation
// template by its proportion/silhouette numbers, not by a word tag.
'use strict';
function cosine(a, b) {
  if (!a || !b || a.length !== b.length || a.length === 0) return -1;
  let dot = 0, na = 0, nb = 0;
  for (let i = 0; i < a.length; i++) { dot += a[i] * b[i]; na += a[i] * a[i]; nb += b[i] * b[i]; }
  if (na === 0 || nb === 0) return -1;
  return dot / (Math.sqrt(na) * Math.sqrt(nb));
}
class LocalVectorStore {
  constructor() { this.points = []; }
  add(id, vector, payload) {
    if (!id || !Array.isArray(vector)) return { ok: false, error: 'id and vector required' };
    this.points.push({ id, vector, payload: payload || {} }); return { ok: true, count: this.points.length };
  }
  search(vector, k = 5, filter) {
    const scored = this.points
      .filter((p) => !filter || Object.entries(filter).every(([key, val]) => p.payload[key] === val))
      .map((p) => ({ id: p.id, score: cosine(vector, p.vector), payload: p.payload }))
      .filter((r) => r.score >= 0)
      .sort((a, b) => b.score - a.score);
    return scored.slice(0, k);
  }
}
function qdrantCollection(name, vectorSize) {
  return { collection: name, vectors_config: { size: vectorSize, distance: 'Cosine' }, note: 'Create this collection in Qdrant before swapping the local store. Payload filters in search() map to Qdrant payload filters.' };
}
module.exports = { cosine, LocalVectorStore, qdrantCollection };
