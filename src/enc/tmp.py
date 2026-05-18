import os
import random

import numpy as np
import pandas as pd
import seaborn as sns
import tqdm
from matplotlib import pyplot as plt

from src.pipe.utils import Timer
from src.preempt.dp_encryptor import SCRIPT_DIR
from src.preempt.glove_enc import GloveEmbedder
from src.preempt.lm_enc import LmEmbedder
from src.preempt.lm_euc_enc import l2_dist
from src.preempt.madlib import Madlib
from src.preempt.tem_enc_gamma import TemEncryptorGamma
from src.util.log_utils import configure_logging

# from src.preempt.mync import Mync

configure_logging()


def tst():
    domain_path = os.path.join(SCRIPT_DIR, "domain/tables.json")
    # words = read_json(domain_path)
    # glove = GloveEmbedder(domain_path)
    # lm = LmEmbedder(domain_path)
    # lme = LmEuclidianEmbedder(domain_path)
    # lmn = LmEmbedderNew(domain_path)
    #
    # words = ["film_actor", "actor"]
    #
    # for w1 in words:
    #     for w2 in words:
    #         print(w1, " -- ", w2, glove.get_distance(w1, w2), lm.get_distance(w1, w2), lme.get_distance(w1, w2))
    # print(w1, " -- ", w2, glove.get_distance(w1, w2), lme.get_distance(w1, w2), lmn.get_distance(w1, w2))


def find_madlib_eps():
    vocab_path = os.path.join(SCRIPT_DIR, "domain/tables.json")
    save_path = "analysis/madlib.csv"
    timer = Timer.start()
    if not os.path.exists(save_path):
        madlib = Madlib(1, vocab_path)
        data = []
        for e in tqdm.tqdm(np.arange(0.1, 10, 1), position=0):
            # for e in tqdm.tqdm(np.arange(0.1, 0.2, 0.1), position=0):
            madlib.per_word_epsilon = e
            candidate_words = ['customer', 'employee', 'film', 'product', 'publisher', 'shop', 'teacher']
            for word in tqdm.tqdm(candidate_words, total=len(candidate_words), position=1, desc="Madlib words"):
                # for word in tqdm.tqdm(madlib.embedder.vocab,position=1, desc="Madlib vocab"):
                same = 0
                words = set()
                for i in tqdm.tqdm(range(200), position=2, total=200):
                    # for i in tqdm.tqdm(range(1000),position=2, total=1000):
                    ew = madlib.enc(word)
                    if ew == word:
                        same += 1
                    words.add(ew)
                data.append({'word': word, 'epsilon': e, 'same': same, 'sample': random.sample(list(words), 10)})
        df = pd.DataFrame(data)
        df.to_csv(save_path)
    df = pd.read_csv(save_path)
    print(timer.lap())
    sns.relplot(data=df, kind="line", x="epsilon", y="same")
    plt.show()


def find_madlib_eps_2():
    vocab_path = os.path.join(SCRIPT_DIR, "domain/tables.json")
    madlib = Madlib(1, vocab_path)
    word = "film"
    data = []
    e = 1
    r = np.arange(0.1, 1000, 2)
    for e in tqdm.tqdm(r, total=len(r)):
        madlib.per_word_epsilon = e
        noisy_emb = madlib.get_noisy_emb(word)
        print(l2_dist(noisy_emb, madlib.embedder.emb[word]))
        data.append({'e': e, 'dist': l2_dist(noisy_emb, madlib.embedder.emb[word])})
    df = pd.DataFrame(data)
    df.to_csv("analysis/madlib_eps_2.csv")
    sns.lineplot(data=df, x="e", y="dist")
    plt.show()
    # dists = madlib.embedder.get_all_distances_for(word)
    # sorted_idx = np.argsort(dists)
    # for i in range(0, 10):
    #     print(madlib.embedder.vocab[sorted_idx[i]], dists[sorted_idx[i]])
    exit(0)
    for i in range(100):
        # for e in np.arange(50, 150, 1):
        #     madlib.per_word_epsilon = e
        ew = madlib.enc(word)
        dist = madlib.embedder.get_distance(word, ew)
        print(f"{e}: {word} -> {ew} | {dist}")


def main():
    find_madlib_eps_2()
    # find_madlib_eps()
    # encryptor = TemEncryptor(vocab_path=vocab_path, per_word_epsilon=40, beta=0.001)
    # for i in np.arange(0.1, 40, 0.2):
    #     encryptor.per_word_epsilon = i
    #     print(i, encryptor.calculate_gamma())
    #
    # print("-" * 100)
    #
    # encryptor = TemEncryptorGamma(vocab_path=vocab_path, per_word_epsilon=40, gamma=0.7)
    # for i in np.arange(0.1, 40, 0.2):
    #     encryptor.per_word_epsilon = i
    #     print(i, encryptor.calculate_beta())

    # vectors = np.array([
    #     [1, 2, 3],
    #     [4, 5, 6],
    #     [7, 8, 9]
    # ])
    # avg = np.mean(vectors, axis=0)
    # print(avg)
    # model = SentenceTransformer('sentence-transformers/all-mpnet-base-v2')
    # glove_vectors = api.load("glove-wiki-gigaword-300")
    # v1 = model.encode("apple fruit")
    # v2 = model.encode("apple company")
    # vp1 = glove_vectors["apple"]
    # vp2 = glove_vectors["company"]
    #
    # dist_1 = l2_dist(v1, v2)
    # print(dist_1)
    # return {word: model.encode(word) for word in tqdm.tqdm(self.vocab, desc="MiniLM")}
    # vocab_path = os.path.join(SCRIPT_DIR, "domain/columns.padded.json")
    # encryptor = TemEncryptorGamma(vocab_path=vocab_path, per_word_epsilon=40, gamma=0.7)
    # encryptor = TemEncryptor(vocab_path=vocab_path, per_word_epsilon=1, beta=0.02)
    # no_nears = 0
    # no_same = 0
    # no_same_near = 0
    # for word in encryptor.embedder.vocab:
    # encryptor.stats(word)
    # enc, is_near = encryptor.enc_near(word)
    # if is_near:
    #     no_nears += 1
    # if enc == word:
    #     no_same += 1
    #     if is_near:
    #         no_same_near += 1

    # print(f"No nears: {no_nears}/{len(encryptor.embedder.vocab)}")
    # print(f"No same: {no_same}/{len(encryptor.embedder.vocab)}")
    # print(f"No same & near: {no_same_near}/{len(encryptor.embedder.vocab)}")

    # tables = encryptor.table_encryptor.embedder.vocab
    # print(len(tables))
    # one_nears = 0
    # near_per = encryptor.table_encryptor.get_near_percent(table)
    # num_nears = len(tables) * near_per
    # enc = encryptor.table_encryptor.enc(table)
    # print(num_nears)
    # print(near_per)
    # print(enc)
    # for table in tables:
    #     near_per = encryptor.table_encryptor.get_near_percent(table)
    #     nears = near_per * len(tables)
    #     if nears < 2:
    #         one_nears += 1
    #         continue
    #     enc = encryptor.encrypt_table(table)
    #     print(nears)
    #     print(table, " -> ", near_per)
    #     print(f"{table} -> {enc}")
    #     break
    return

    vocab_path = os.path.join(SCRIPT_DIR, "domain/columns.padded.json")
    # vocab_path = os.path.join(SCRIPT_DIR, "domain/literals.json")
    save_path = os.path.join(SCRIPT_DIR, "analysis/columns.csv")
    if os.path.exists(save_path):
        df = pd.read_csv(save_path)
    else:
        data = []
        for gamma in tqdm.tqdm(np.arange(0, 2, 0.01)):
            encryptor = TemEncryptorGamma(vocab_path=vocab_path, per_word_epsilon=2,
                                          gamma=gamma)
            vocab = encryptor.embedder.vocab
            print(len(vocab))
            vals = []
            for w in vocab:
                enc = encryptor.get_near_percent(w)
                vals.append(enc)
                # print(f"Near percent: {w} -> {enc:.5f} | {enc * len(vocab)}")
            arr = np.array(vals)
            avg = arr.mean()
            print(f"Avg: {avg} | {arr.mean() * len(vocab)}")
            # if avg > 0.5:
            #     raise RuntimeError
            data.append({'gamma': gamma, 'avg': arr.mean()})
        df = pd.DataFrame(data)
        df.to_csv(save_path)
    # df = df[df['gamma'] < 1]
    sns.relplot(data=df, kind="line", x="gamma", y="avg")
    plt.show()
    return

    # encryptor = MyDpEncryptor(
    #     "domain/tables.json",
    #     "domain/columns.json",
    #     "domain/literals.json",
    #     eps=2,
    #     thresh=10,
    #     n_elements=100
    # )

    # table_domain = StringRepo.create("domain/tables.json", pad_prefix="pad_table", pad_count=75)
    # table_domain.save("domain/tables.padded.json")
    # column_domain = StringRepo.create(os.path.join("domain/columns.json"), pad_prefix="pad_col",
    #                                   pad_count=100)
    # column_domain.save("domain/columns.padded.json")

    # print(table_domain.size)
    # print(len(table_domain))
    # mync = Mync(epsilon=4, beta=0.002, vocab_path="domain/tables.json")
    # for v in read_json("domain/tables.json"):
    #     enc = mync.enc(v)
    #     print("ENC:", enc)
    # cands = mync.candidates("actor")
    # print(cands)
    # print(len(cands))
    # mync = LmEmbedder("data/vocab.json")
    # mync = GloveEmbedder("data/vocab.json")
    # pairs = [
    #     ("apple", "movie"),
    #     ("great", "good"),
    #     ("best", "worst"),
    #     ("film", "people")
    # ]
    # for (x, y) in pairs:
    #     print(f"{x}---{y} = {mync.get_distance(x, y)}")
    vocab_path = os.path.join(SCRIPT_DIR, "domain/tables.padded.json")
    embedder = GloveEmbedder(vocab_path)
    s1 = "city"
    s2 = "country"
    s3 = "zip_code"
    s4 = 'recipe'

    emb = embedder.emb[s1]
    print(emb)
    print(len(emb))
    # d = embedder.get_distance(s1, s2)
    # print(d)
    # d = embedder.get_distance(s1, s3)
    # print(d)
    # d = embedder.get_distance(s1, s4)
    # print(d)
    #
    embedder = LmEmbedder(vocab_path)
    emb = embedder.emb[s1]
    print(emb)
    print(len(emb))
    # d = embedder.get_distance(s1, s2)
    # print(d)
    # d = embedder.get_distance(s1, s3)
    # print(d)
    # d = embedder.get_distance(s1, s4)
    # print(d)


if __name__ == '__main__':
    main()
