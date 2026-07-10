import numpy as np
from loguru import logger

from src.enc.embedder.lm_embedder import LmEuclidianEmbedder
from src.enc.string_repo import normalize_str


class TemBeta:
    def __init__(self, per_word_epsilon, beta, vocab_path: str):
        self.embedder = LmEuclidianEmbedder(vocab_path)
        self.per_word_epsilon = per_word_epsilon
        self.beta = beta
        self.gamma = self.calculate_gamma()
        logger.debug(f"Gamma = {self.gamma}")

    def stats(self, word):
        distances = self.embedder.get_all_distances_for(word)
        logger.info(f"Gamma = {self.gamma}")
        logger.info(f"Beta = {self.beta}")
        logger.info(f"Epsilon = {self.per_word_epsilon}")
        logger.info(f"Bot = {self.bot_score(distances)}")

    def calculate_gamma(self):
        vocab_size = len(self.embedder.vocab)
        term_to_log = ((vocab_size - 1) * (1 - self.beta)) / self.beta
        gamma = (2 / self.per_word_epsilon) * np.log(term_to_log)

        return gamma

    def calculate_beta(self):
        vocab_size = len(self.embedder.vocab)
        nom = vocab_size - 1
        denom = vocab_size - 1 + np.exp((self.per_word_epsilon * self.gamma) / 2)
        return nom / denom

    def partition(self, distances, word):
        near_indices = np.where(distances <= self.gamma)[0]
        far_indices = np.where(distances > self.gamma)[0]
        return near_indices, far_indices

    def get_near_percent(self, word):
        distances = self.embedder.get_all_distances_for(word)
        near_indices, far_indices = self.partition(distances, word)
        assert len(near_indices) + len(far_indices) == len(distances)
        return len(near_indices) / len(distances)

    def bot_score(self, far_indices):
        part = (2 * np.log(len(far_indices)) / self.per_word_epsilon)
        return (-self.gamma) + part

    def get_idx(self, word):
        for i in self.embedder.vocab:
            if self.embedder.vocab[i] == word:
                return i
        return -1

    def enc_near(self, word):
        word = normalize_str(word)
        distances = self.embedder.get_all_distances_for(word)
        logger.debug(f"Max dist: {np.max(distances)}")
        logger.debug(f"Min dist: {np.min(distances)}")
        near_indices, far_indices = self.partition(distances, word)
        scores = distances * -1
        logger.debug(f"Max score: {np.max(scores)}")
        logger.debug(f"Min score: {np.min(scores)}")
        if len(far_indices) > 0:
            scores[far_indices] = self.bot_score(far_indices)
        before_scores = np.copy(scores)
        before_top = np.argmax(before_scores)
        logger.debug(f"Bot score: {self.bot_score(far_indices)}")
        logger.debug(
            f"Before Top : {self.embedder.vocab[before_top]} {before_scores[before_top]} -> {scores[before_top]}")
        gumbel_noise = np.random.gumbel(0, 2 / self.per_word_epsilon, size=scores.shape)
        scores += gumbel_noise
        # logger.info(f"Nears for {word}")
        # for i in near_indices:
        #     logger.info(f"Near: {self.embedder.vocab[i]} {before_scores[i]} -> {scores[i]}")

        chosen_index = np.argmax(scores)
        logger.debug(
            f"Top : {self.embedder.vocab[chosen_index]} {before_scores[chosen_index]} -> {scores[chosen_index]}")
        if chosen_index in far_indices:
            logger.debug(f"Choosing random far for {word}")
            chosen_index = np.random.choice(far_indices)
            is_near = False
        else:
            is_near = True
        encrypted = self.embedder.vocab[chosen_index]
        if encrypted == word:
            logger.debug(f"Encrypting to same {word}")
        return encrypted, is_near

    def enc(self, word):
        enc_word, is_near = self.enc_near(word)
        return enc_word
