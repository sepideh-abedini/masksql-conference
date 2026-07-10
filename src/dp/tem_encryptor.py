import numpy as np

from src.dp.lm_embedder import LmEuclidianEmbedder, normalize


class FixedTemEncryptor:
    def __init__(self, gamma, vocab_path: str):
        self.embedder = LmEuclidianEmbedder(vocab_path)
        self.gamma = gamma

    def calculate_beta(self, per_word_epsilon):
        vocab_size = len(self.embedder.vocab)
        nom = vocab_size - 1
        denom = vocab_size - 1 + np.exp((per_word_epsilon * self.gamma) / 2)
        return nom / denom

    def partition(self, distances, word):
        near_indices = np.where(distances <= self.gamma)[0]
        far_indices = np.where(distances > self.gamma)[0]
        return near_indices, far_indices

    def get_near_percent(self, word):
        distances = self.embedder.get_all_distances_for(word)
        near_indices, far_indices = self.partition(distances, word)
        assert len(near_indices) + len(far_indices) == len(distances)
        return len(near_indices)

    def get_nears(self, word):
        distances = self.embedder.get_all_distances_for(word)
        near_indices, far_indices = self.partition(distances, word)
        return [self.embedder.vocab[i] for i in near_indices]

    def bot_score(self, per_word_epsilon, far_indices):
        part = (2 * np.log(len(far_indices)) / per_word_epsilon)
        return (-self.gamma) + part

    def get_idx(self, word):
        for i in self.embedder.vocab:
            if self.embedder.vocab[i] == word:
                return i
        return -1

    def enc(self, per_word_epsilon, word):
        word = normalize(word)
        distances = self.embedder.get_all_distances_for(word)
        near_indices, far_indices = self.partition(distances, word)
        scores = distances * -1

        if len(far_indices) > 0:
            bot_noise = np.random.gumbel(0, 2 / per_word_epsilon)
            bot_score = self.bot_score(per_word_epsilon, far_indices)
            scores[far_indices] = bot_score + bot_noise
            # print("Noisy bot score:", bot_score, "->", bot_score + bot_noise)

        before_scores = np.copy(scores)
        gumbel_noise = np.zeros_like(scores)
        gumbel_noise[near_indices] = np.random.gumbel(0, 2 / per_word_epsilon, size=len(near_indices))
        scores += gumbel_noise
        for i in far_indices:
            assert before_scores[i] == scores[i]
        chosen_index = np.argmax(scores)
        if chosen_index in far_indices:
            # logger.info(f"Choosing random far for {word}")
            chosen_index = np.random.choice(far_indices)

        encrypted = self.embedder.vocab[chosen_index]
        return encrypted
