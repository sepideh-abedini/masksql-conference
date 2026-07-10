import os
from abc import ABC, abstractmethod
from pathlib import Path

import numpy as np
from loguru import logger
from sentence_transformers import SentenceTransformer

from src.utils.json_utils import read_json


class Embedder(ABC):
    def __init__(self, vocab_path, model_id: str):
        self.model = SentenceTransformer(model_id)
        self.model_id = model_id
        self.norm_reverse = dict()
        self.vocab_path = vocab_path
        self.vocab = list(map(self.normalize_str, read_json(vocab_path)))
        self.word_to_idx = {word: i for i, word in enumerate(self.vocab)}
        self.emb_file = f".cache/emb_{self.name}.npy"
        self.dist_file = f".cache/dist_{self.name}.npy"
        self.emb = self._load_or_create_embeddings()
        self.dist_matrix = self._load_or_create_distances()
        self.embeddings = np.array([self.emb[w] for w in self.vocab])

    def normalize_str(self, word):
        normalized_word = word.replace("_", " ").replace("-", " ").lower().strip()
        self.norm_reverse[normalized_word] = word
        return normalized_word

    def get_word_at_idx(self, idx):
        normalized_word = self.vocab[idx]
        return self.norm_reverse[normalized_word]

    @property
    def name(self):
        model_name = self.model.model_card_data.base_model.replace("/", "-")
        return f"{self.__class__.__name__}_{model_name}_{Path(self.vocab_path).stem.split('.')[0]}"

    @abstractmethod
    def _generate_embeddings(self):
        pass

    @abstractmethod
    def _compute_distance_matrix(self, embeddings_array):
        pass

    def _load_or_create_embeddings(self):
        if os.path.exists(self.emb_file):
            word2vec = np.load(self.emb_file, allow_pickle=True).item()
            logger.debug(f"Embeddings loaded: {len(word2vec)}")
            return word2vec

        word2vec = self._generate_embeddings()
        logger.info(f"Embeddings created: {len(word2vec)} @ {self.emb_file}")
        np.save(self.emb_file, word2vec)
        return word2vec

    def _load_or_create_distances(self):
        if os.path.exists(self.dist_file):
            dist_matrix = np.load(self.dist_file)
            logger.debug(f"Distances loaded: {dist_matrix.shape}")
            return dist_matrix

        embeddings_array = np.array([self.emb[word] for word in self.vocab])
        dist_matrix = self._compute_distance_matrix(embeddings_array)

        logger.info(f"Distances created: {dist_matrix.shape} @ {self.dist_file}")
        np.save(self.dist_file, dist_matrix)
        return dist_matrix

    def get_distance(self, word1, word2):
        word1, word2 = self.normalize_str(word1), self.normalize_str(word2)
        try:
            return self.dist_matrix[self.word_to_idx[word1], self.word_to_idx[word2]]
        except KeyError:
            return None

    def get_all_distances_for(self, word):
        word = self.normalize_str(word)
        if word not in self.word_to_idx:
            raise ValueError(f"'{word}' not in vocabulary.")
        idx = self.word_to_idx[word]
        return self.dist_matrix[idx]
