import numpy as np
from scipy.spatial.distance import cdist

from src.enc.embedder.embedder import Embedder
from src.hub import EMBEDDER_ID


def normalize(x: np.ndarray) -> np.ndarray:
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def l2_to_cosine(x: np.ndarray) -> float:
    return 1 - ((x * x) / 2)


class LmEuclidianEmbedder(Embedder):
    def __init__(
        self, vocab_path: str, model_id: str = EMBEDDER_ID
    ) -> None:
        super().__init__(vocab_path, model_id)
        self.model_id = model_id

    def get_emb(self, word: str) -> np.ndarray:
        word = self.__normalize_str(word)
        return self.emb[word]

    def _generate_embeddings(self) -> dict[str, np.ndarray]:
        vectors = self.model.encode(self.vocab, show_progress_bar=True)
        pairs = zip(self.vocab, vectors)
        return dict(pairs)

    def _compute_distance_matrix(self, embeddings_array: np.ndarray) -> np.ndarray:
        unit = normalize(embeddings_array)
        return cdist(unit, unit)
