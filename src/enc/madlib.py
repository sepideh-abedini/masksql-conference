import numpy as np
from loguru import logger

from src.preempt.lm_euc_enc import LmEuclidianEmbedder


class Madlib:
    def __init__(self, per_word_epsilon, vocab_path: str):
        # self.embedder = LmEuclidianEmbedder(vocab_path, "Qwen/Qwen3-Embedding-0.6B")
        self.embedder = LmEuclidianEmbedder(vocab_path, 'sentence-transformers/all-mpnet-base-v2')
        self.per_word_epsilon = per_word_epsilon
        self.enc_cache = {}

    def get_noise_vector(self, n: int):
        theta = 1 / self.per_word_epsilon
        l = np.random.gamma(n, theta)
        mean = np.zeros(n)
        cov = np.eye(n)
        v = np.random.multivariate_normal(mean, cov)
        nv = v / np.linalg.norm(v)
        return l * nv

    def get_noise_for_word(self, word):
        word_emb = self.embedder.get_emb(word)
        noise_vector = self.get_noise_vector(word_emb.shape[0])
        return noise_vector

    def get_noisy_emb(self, word):
        noise_vector = self.get_noise_for_word(word)
        word_emb = self.embedder.get_emb(word)
        noisy_emb = word_emb + noise_vector
        return noisy_emb

    def enc(self, word):
        if word in self.enc_cache:
            return self.enc_cache[word]
        embeddings = self.embedder.embeddings
        word_emb = self.embedder.get_emb(word)
        noise_vector = self.get_noise_vector(word_emb.shape[0])
        noisy_emb = word_emb + noise_vector
        diffs = embeddings - noisy_emb
        norms = np.linalg.norm(diffs, axis=1)
        nearest_idx = np.argmin(norms)
        new_word = self.embedder.get_word_at_idx(nearest_idx)
        # logger.info(f"Encrypting: {word} -> {new_word}")
        self.enc_cache[word] = new_word
        return new_word
