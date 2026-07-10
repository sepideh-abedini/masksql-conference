import math

from natsort import natsorted

from src.utils.json_utils import write_json, read_json


def normalize_str(s: str) -> str:
    return s.strip().strip("'").strip("\"").strip("%").lower()


class StringRepo:
    def __init__(self, data: list[str]):
        data = set(data)
        data = list(data)
        data = list(map(lambda x: x.lower(), data))
        data = natsorted(data)
        self.repo = dict()
        self.reverse = dict()
        for i, s in enumerate(data):
            self.repo[i] = s
            self.reverse[s] = i

    @staticmethod
    def create(data_file, pad_prefix=None, pad_count=-1, limit=-1):
        data = read_json(data_file)
        if pad_prefix:
            data.extend(StringRepo.get_pad_values(pad_prefix, pad_count))
        if limit > 0:
            data = data[:limit]
        return StringRepo(data)

    @staticmethod
    def get_pad_values(pad_prefix: str, pad_count: int):
        pads = []
        for i in range(pad_count):
            pads.append(f"{pad_prefix}_{i}")
        return pads

    def get_idx(self, s: str) -> int:
        s = normalize_str(s)
        # s = s.lower().strip()
        return self.reverse[s]

    def get_str(self, idx: int) -> str:
        return self.repo[idx]

    @property
    def size(self):
        return len(self.repo)

    @property
    def data(self):
        return list(self.repo.values())

    @property
    def pad_size(self):
        return math.ceil(math.log10(self.size))

    def save(self, path):
        write_json(path, list(self.repo.values()))


def merge_domains(x: StringRepo, y: StringRepo) -> StringRepo:
    merged_data = x.data + y.data
    return StringRepo(merged_data)
