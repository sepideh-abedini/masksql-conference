import numpy as np
import tqdm

from src.old.preempt.embedder import Embedder


def normalize(x):
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def l2_dist(x, y):
    x = normalize(x)
    y = normalize(y)
    l2_distance = np.linalg.norm(x - y)
    return l2_distance


class LmEuclidianEmbedder(Embedder):
    def __init__(self, vocab_path):
        super().__init__(vocab_path)

    def _generate_embeddings(self):
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer('all-MiniLM-L12-v2')
        return {word: model.encode(word) for word in tqdm.tqdm(self.vocab, desc="MiniLM")}

    def _compute_distance_matrix(self, embeddings_array):
        n = len(embeddings_array)
        dist_matrix = np.zeros((n, n))
        for i in tqdm.tqdm(range(n), total=n):
            for j in range(n):
                    dist_matrix[i, j] = l2_dist(embeddings_array[i], embeddings_array[j])
        return dist_matrix
