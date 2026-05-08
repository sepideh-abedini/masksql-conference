import tqdm

from src.old.preempt.lm_euc_enc import LmEuclidianEmbedder


class LmEmbedderNew(LmEuclidianEmbedder):
    def __init__(self, vocab_path):
        super().__init__(vocab_path)

    def _generate_embeddings(self):
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer('sentence-transformers/all-mpnet-base-v2')
        return {word: model.encode(word) for word in tqdm.tqdm(self.vocab, desc="MiniLM")}
