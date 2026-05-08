import json
import os

import numpy as np
import tqdm
from sentence_transformers import SentenceTransformer

from src.old.preempt.encryptor import Encryptor


class DpEncryptorOld(Encryptor):
    def __init__(self, table_domain_file: str, column_domain_file: str, literal_domain_file: str, eps: float,
                 thresh: float, n_elements: int):
        self.table_embed_file = table_domain_file.split(".")[0] + ".npy"
        self.column_embed_file = column_domain_file.split(".")[0] + ".npy"
        self.literal_embed_file = literal_domain_file.split(".")[0] + ".npy"
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.eps = eps
        self.t = thresh
        self.eps_per_link = eps / n_elements
        self.encryptions = {}  # store encryptions to ensure consistent encryption across multiple calls

        if not os.path.exists(self.table_embed_file) or not os.path.exists(
                self.column_embed_file) or not os.path.exists(self.literal_embed_file):
            print("Embedding files not found. Creating embedding files...")

            self.create_embedding(table_domain_file, self.table_embed_file, self.model)
            self.create_embedding(column_domain_file, self.column_embed_file, self.model)
            self.create_embedding(literal_domain_file, self.literal_embed_file, self.model)

    def cosine_distance(self, vec1, vec2):
        return 1 - (np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2)))

    def create_embedding(self, source, dst, model):
        with open(source) as f:
            source_data = json.load(f)

        word2vec = {}
        for item in tqdm.tqdm(source_data):
            word2vec[item] = model.encode(item)
        np.save(dst, word2vec)
        print(f"Created embedding file: {dst}")

    def trunc_expo_mech(self, embedding_file, element_x):
        # Algo 3 from https://arxiv.org/pdf/2107.07928

        embeddings = np.load(embedding_file, allow_pickle=True).item()
        x_vector = self.model.encode(element_x)
        all_candidate_keys = list(embeddings.keys())
        scores = np.array([-1 * self.cosine_distance(x_vector, emb) for emb in
                           embeddings.values()])  # score is negative distance because we want to select candidates with high similarity (low distance)

        # get the indices of candidates with scores above the threshold (i.e. distance below threshold)
        candidate_indices = np.where(scores >= -self.t)[0]
        non_candidate_indices = np.where(scores < -self.t)[0]

        if len(candidate_indices) == 0:
            print(f"No candidates below threshold. Randomly choosing element")
            chosen_index = np.random.choice(non_candidate_indices)

        else:
            dummy_score = -self.t + (2 * np.log(len(non_candidate_indices))) / self.eps_per_link
            scores[non_candidate_indices] = dummy_score
            gumbel_noise = np.random.gumbel(0, 2 / self.eps_per_link, size=scores.shape)
            scores += gumbel_noise
            chosen_index = np.argmax(scores)

            if chosen_index in non_candidate_indices:  # randomly choose from non-candidates
                chosen_index = np.random.choice(non_candidate_indices)
        self.encryptions[element_x] = all_candidate_keys[chosen_index]
        return all_candidate_keys[chosen_index]

    def encrypt_table(self, table: str) -> str:
        if table in self.encryptions:
            return self.encryptions[table]
        return self.trunc_expo_mech(self.table_embed_file, table)

    def decrypt_table(self, table: str) -> str:
        decryption = {v: k for k, v in self.encryptions.items()}
        if table in decryption:
            return decryption[table]
        else:
            raise ValueError(f"{table} not found in encryptions")

    def encrypt_column(self, column: str) -> str:
        if column in self.encryptions:
            return self.encryptions[column]
        return self.trunc_expo_mech(self.column_embed_file, column)

    def decrypt_column(self, column: str) -> str:
        decryption = {v: k for k, v in self.encryptions.items()}
        if column in decryption:
            return decryption[column]
        else:
            raise ValueError(f"{column} not found in encryptions")

    def encrypt_literal(self, literal: str) -> str:
        if literal in self.encryptions:
            return self.encryptions[literal]
        return self.trunc_expo_mech(self.literal_embed_file, literal)

    def decrypt_literal(self, literal: str) -> str:
        decryption = {v: k for k, v in self.encryptions.items()}
        if literal in decryption:
            return decryption[literal]
        else:
            raise ValueError(f"{literal} not found in encryptions")
