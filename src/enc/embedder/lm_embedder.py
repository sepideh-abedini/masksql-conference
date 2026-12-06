import numpy as np
import tqdm

from src.enc.embedder.embedder import Embedder


def normalize(x: np.ndarray) -> np.ndarray:
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def l2_dist(x: np.ndarray, y: np.ndarray) -> float:
    x = normalize(x)
    y = normalize(y)
    return np.linalg.norm(x - y)


def l2_to_cosine(x: np.ndarray) -> float:
    return 1 - ((x * x) / 2)


class LmEuclidianEmbedder(Embedder):
    def __init__(
        self, vocab_path: str, model_id: str = "sentence-transformers/all-mpnet-base-v2"
    ) -> None:
        super().__init__(vocab_path, model_id)
        self.model_id = model_id

    def get_emb(self, word: str) -> np.ndarray:
        word = self.__normalize_str(word)
        return self.emb[word]

    def _generate_embeddings(self) -> dict[str, np.ndarray]:
        return {
            word: self.model.encode(word)
            for word in tqdm.tqdm(self.vocab, desc=self.model_id)
        }

    def _compute_distance_matrix(self, embeddings_array: np.ndarray) -> np.ndarray:
        n = len(embeddings_array)
        dist_matrix = np.zeros((n, n))
        for i in tqdm.tqdm(range(n), total=n):
            for j in range(n):
                dist_matrix[i, j] = l2_dist(embeddings_array[i], embeddings_array[j])
        return dist_matrix
