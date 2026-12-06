from src.enc.embedder.embedder import Embedder
from src.enc.embedder.lm_embedder import LmEuclidianEmbedder


embedders: dict[str, Embedder] = {}


class EmbedderRepo:
    @staticmethod
    def get(vocab_path: str) -> Embedder:
        if vocab_path not in embedders:
            embedder = LmEuclidianEmbedder(vocab_path)
            embedders[vocab_path] = embedder
        return embedders[vocab_path]
