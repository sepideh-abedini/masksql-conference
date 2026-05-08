import tqdm

from src.old.preempt.embedder import Embedder


class LmEmbedder(Embedder):
    def __init__(self, vocab_path):
        super().__init__(vocab_path)

    def _generate_embeddings(self):
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer('all-MiniLM-L6-v2')
        return {word: model.encode(word) for word in tqdm.tqdm(self.vocab, desc="MiniLM")}

    def _compute_distance_matrix(self, embeddings_array):
        from sklearn.metrics.pairwise import cosine_similarity
        return 1 - cosine_similarity(embeddings_array)
