from loguru import logger


def seq_covers(seq: list[int], cover: list[int]) -> bool:
    sorted_cover = sorted(cover, reverse=True)
    sorted_seq = sorted(seq, reverse=True)
    if len(sorted_seq) > len(sorted_cover):
        return False
    for s, c in zip(sorted_seq, sorted_cover):
        if s > c:
            return False
    return True


def compute_idx_mapping(seq: list[int], cover: list[int]):
    mapping = {}
    seq_asc = sorted(seq)
    cover_asc = sorted(cover)
    i = len(seq_asc) - 1
    while len(mapping) < len(seq_asc):
        for j in range(len(cover_asc)):
            if seq_asc[i] <= cover_asc[j] and j not in mapping.values():
                mapping[i] = j
                i -= 1
                break
    return mapping


def compute_value_mapping(seq: list[int], cover: list[int]) -> tuple[list[tuple[int, int]], list[int]]:
    seq_asc = sorted(seq)
    cover_asc = sorted(cover)
    m = compute_idx_mapping(seq_asc, cover_asc)
    column_update_pairs = []
    updated_tables = []
    for i, j in m.items():
        updated_cols = cover_asc[j]
        column_update_pairs.append((seq_asc[i], updated_cols))
        updated_tables.append(updated_cols)
    for t in updated_tables:
        cover_asc.remove(t)
    return column_update_pairs, cover_asc


class ColCoverCalc:
    def __init__(self, max_table, max_col):
        self.max_table = max_table
        self.max_col = max_col

    def normalize_seqs(self, seq):
        norm_seq = []
        for elem in seq:
            if elem > self.max_col:
                logger.debug(f"Too many cols: {elem}")
                elem = self.max_col
            norm_seq.append(elem)
        norm_seq = sorted(norm_seq, reverse=True)
        if len(norm_seq) > self.max_table:
            logger.debug(f"Too many tables: {len(norm_seq)}")
            norm_seq = norm_seq[:self.max_table]
        return norm_seq

    def calc_cover_seq(self, seqs: list[list[int]]) -> list[int]:
        seqs = list(map(self.normalize_seqs, seqs))
        max_len = max(map(len, seqs))
        sorts = list(map(lambda s: sorted(s, reverse=True), seqs))
        cover_seq = []
        for i in range(max_len):
            cover_num = max(map(lambda s: s[i] if i < len(s) else 0, sorts))
            cover_seq.append(cover_num)
        cover_seq = sorted(cover_seq)
        return cover_seq

    def calc_cover_seq_offset(self, seqs: list[list[int]], offset: int, k: int) -> list[int]:
        cover_seq = self.calc_cover_seq(seqs)
        cover_seq_sorted = sorted(cover_seq, reverse=True)
        for i in range(min(k, len(cover_seq_sorted))):
            cover_seq_sorted[i] += offset
        return cover_seq_sorted

    def __verify_cover_seq(self, seq: list[int], cover: list[int]):
        sorted_cover = sorted(cover, reverse=True)
        sorted_seq = sorted(seq, reverse=True)
        for s, c in zip(sorted_seq, sorted_cover):
            assert s <= c

    def __compute_idx_mapping(self, seq: list[int], cover: list[int]):
        self.__verify_cover_seq(seq, cover)
        mapping = {}
        seq_asc = sorted(seq)
        cover_asc = sorted(cover)
        i = 0
        while len(mapping) < len(seq_asc):
            for j in range(len(cover_asc)):
                if seq_asc[i] <= cover_asc[j] and j not in mapping.values():
                    mapping[i] = j
                    i += 1
                    break
        return mapping

    def __compute_value_mapping(self, seq: list[int], cover: list[int]):
        self.__verify_cover_seq(seq, cover)
        mapping = {}
        seq_asc = sorted(seq)
        cover_asc = sorted(cover)
        m = self.__compute_idx_mapping(seq_asc, cover_asc)
        value_pairs = []
        for i, j in m.items():
            value_pairs.append((seq_asc[i], cover_asc[j]))
        return value_pairs

    def __get_pad_diff(self, seq: list[int], cover: list[int], m: dict[int, int]) -> list[int]:
        padded = []
        for i in range(len(seq)):
            if i in m:
                j = m[i]
                padded.append(cover[j] - seq[i])
            else:
                padded.append(0)
        return padded
