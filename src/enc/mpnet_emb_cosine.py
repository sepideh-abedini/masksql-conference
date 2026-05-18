import numpy as np
import tqdm

from src.preempt.lm_enc import LmEmbedder
from src.preempt.lm_euc_enc import LmEuclidianEmbedder


class MpnetEmbedderCosine(LmEmbedder):
    def __init__(self, vocab_path):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer('sentence-transformers/all-mpnet-base-v2')
        super().__init__(vocab_path)

    def _generate_embeddings(self):
        return {word: self.model.encode(word) for word in tqdm.tqdm(self.vocab, desc="MiniLM")}

    def _compute_distance_matrix(self, embeddings_array):
        n = len(embeddings_array)
        dist_matrix = np.zeros((n, n))
        for i in tqdm.tqdm(range(n), total=n):
            for j in range(n):
                emb_i = embeddings_array[i]
                emb_j = embeddings_array[j]
                dist_matrix[i, j] = self.model.similarity(emb_i, emb_j)
        return dist_matrix
