import numpy as np

from src.enc.embedder_repo import EmbedderRepo


def normalize(s: str) -> str:
    return s.strip().strip("'").strip('"').strip("%").lower()


class FixedTemEncryptor:
    def __init__(self, vocab_path: str, gamma: float):
        self.embedder = EmbedderRepo.get(vocab_path)
        self.gamma = gamma

    def __partition(
        self, distances: np.ndarray, word: str
    ) -> tuple[np.ndarray, np.ndarray]:
        near_indices = np.where(distances <= self.gamma)[0]
        far_indices = np.where(distances > self.gamma)[0]
        return near_indices, far_indices

    def __bot_score(self, per_word_epsilon: float, far_indices: np.ndarray) -> float:
        part = 2 * np.log(len(far_indices)) / per_word_epsilon
        return (-self.gamma) + part

    def enc(self, word: str, per_word_epsilon: float) -> str:
        word = normalize(word)
        distances = self.embedder.get_all_distances_for(word)
        near_indices, far_indices = self.__partition(distances, word)
        scores = distances * -1

        if len(far_indices) > 0:
            bot_noise = np.random.gumbel(0, 2 / per_word_epsilon)
            bot_score = self.__bot_score(per_word_epsilon, far_indices)
            scores[far_indices] = bot_score + bot_noise

        before_scores = np.copy(scores)
        gumbel_noise = np.zeros_like(scores)
        gumbel_noise[near_indices] = np.random.gumbel(
            0, 2 / per_word_epsilon, size=len(near_indices)
        )
        scores += gumbel_noise
        for i in far_indices:
            assert before_scores[i] == scores[i]
        chosen_index = np.argmax(scores)
        if chosen_index in far_indices:
            chosen_index = np.random.choice(far_indices)

        return self.embedder.vocab[chosen_index]
