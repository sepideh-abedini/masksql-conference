import math

from natsort import natsorted

from src.utils.json_utils import read_json, write_json


def normalize_str(s: str) -> str:
    return s.strip().strip("'").strip('"').strip("%").lower()


class StringRepo:
    def __init__(self, data: list[str]):
        unique_data = list(set(data))
        unique_data = [x.lower() for x in unique_data]
        unique_data = natsorted(unique_data)
        self.repo = {}
        self.reverse = {}
        for i, s in enumerate(unique_data):
            self.repo[i] = s
            self.reverse[s] = i

    @staticmethod
    def create(
        data_file: str,
        pad_prefix: str | None = None,
        pad_count: int = -1,
        limit: int = -1,
    ) -> "StringRepo":
        data = read_json(data_file)
        if pad_prefix is not None:
            data.extend(StringRepo.get_pad_values(pad_prefix, pad_count))
        if limit > 0:
            data = data[:limit]
        return StringRepo(data)

    @staticmethod
    def get_pad_values(pad_prefix: str, pad_count: int) -> list[str]:
        pads = []
        for i in range(pad_count):
            pads.append(f"{pad_prefix}_{i}")
        return pads

    def get_idx(self, s: str) -> int:
        s = normalize_str(s)
        return self.reverse[s]

    def get_str(self, idx: int) -> str:
        return self.repo[idx]

    @property
    def size(self) -> int:
        return len(self.repo)

    @property
    def data(self) -> list[str]:
        return list(self.repo.values())

    @property
    def pad_size(self) -> int:
        return math.ceil(math.log10(self.size))

    def save(self, path: str) -> None:
        write_json(path, list(self.repo.values()))


def merge_vocabs(x: StringRepo, y: StringRepo) -> StringRepo:
    merged_data = x.data + y.data
    return StringRepo(merged_data)
