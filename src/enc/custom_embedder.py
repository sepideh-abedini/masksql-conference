import os
from abc import ABC, abstractmethod
from pathlib import Path

import numpy as np
from loguru import logger
from sentence_transformers import SentenceTransformer

from src.preempt.lm_euc_enc import l2_dist
from ut.json_utils import read_json


class CustomEmbedder:
    def __init__(self, vocab: list[str], model_id: str):
        self.vocab = vocab
        self.model_id = model_id
        self.model = SentenceTransformer(model_id)

    def get_pairwise_dists(self):
        print(self.model_id, self.model.get_sentence_embedding_dimension())
        embeddings = {
            v: self.model.encode(v, normalize_embeddings=True)
            for v in self.vocab
        }

        for v1 in self.vocab:
            e1 = embeddings[v1]

            sims = []
            for v2 in self.vocab:
                e2 = embeddings[v2]
                cosine = float(np.dot(e1, e2))
                dist = np.linalg.norm(e1 - e2)
                sims.append((cosine, dist, v2))
            sims.sort(reverse=True)
            print(f"\n{v1}")
            for cosine, dist, v2 in sims:
                print(f"  {v2:<30} cosine={cosine:.3f} l2={dist:.3f}")
