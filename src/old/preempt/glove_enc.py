import gensim.downloader as api
import numpy as np

from loguru import logger

from src.old.preempt.embedder import Embedder


class GloveEmbedder(Embedder):
    def __init__(self, vocab_path):
        self.model_name = "glove-wiki-gigaword-300"
        super().__init__(vocab_path)

    def _generate_embeddings(self):
        print(f"Loading {self.model_name} via gensim...")
        # This automatically downloads the file to ~/gensim-data if not present
        glove_vectors = api.load(self.model_name, )

        dim = glove_vectors.vector_size
        word2vec = {}

        num_zeros = 0
        for word in self.vocab:
            if word in glove_vectors:
                word2vec[word] = glove_vectors[word]
            else:
                word2vec[word] = np.zeros(dim)
                num_zeros += 1
        logger.warning(f"Num zeros: {num_zeros}")

        return word2vec

    def _compute_distance_matrix(self, embeddings_array):
        from sklearn.metrics.pairwise import euclidean_distances
        return euclidean_distances(embeddings_array)
