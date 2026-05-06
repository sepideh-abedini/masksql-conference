import os
import random
import time
from typing import Dict, List

RANDOM_SEED = int(os.getenv("RANDOM_SEED", 458))

from src.pipe.processor.list_transformer import JsonListTransformer
from ut.json_utils import write_json


class AddConstantProp(JsonListTransformer):
    def __init__(self, prop, const_value):
        super().__init__()
        self.prop = prop
        self.const_value = const_value

    async def _process_row(self, row: Dict) -> Dict:
        self.set_prop(row, self.prop, self.const_value)
        return row


class Counter(JsonListTransformer):
    def __init__(self, label="Count"):
        super().__init__()
        self.label = label
        self.count = 0

    def _post_run(self):
        print(f"{self.label} = {self.count}")

    async def _process_row(self, row: Dict) -> Dict:
        self.count += 1
        return row


class CountIf(Counter):
    def __init__(self, label, predicate):
        super().__init__(label)
        self.total = 0
        self.predicate = predicate

    def _post_run(self):
        print(f"{self.label}: {self.count}/{self.total}")

    async def _process_row(self, row: Dict) -> Dict:
        self.total += 1
        if self.predicate(row):
            return await super()._process_row(row)
        else:
            return row


class FilterProps(JsonListTransformer):
    def __init__(self, props: List[str|tuple[str, str]]):
        super().__init__()
        self.props = props

    async def _process_row(self, row: Dict) -> Dict:
        new_row = {}
        for prop in self.props:
            if isinstance(prop, tuple):
                old_name, new_name = prop
            else:
                old_name = new_name = prop
            value = self.get_prop(row, old_name)
            self.set_prop(new_row, new_name, value)
        return new_row

class RenameProps(JsonListTransformer):
    def __init__(self, rename_map: Dict[str, str]):
        super().__init__()
        self.rename_map = rename_map

    async def _process_row(self, row: Dict) -> Dict:
        new_row = row.copy()
        for old_prop, new_prop in self.rename_map.items():
            if old_prop in new_row:
                new_row[new_prop] = new_row.pop(old_prop)
        return new_row

class ShuffleList(JsonListTransformer):
    async def _process_row(self, row: Dict) -> Dict:
        return row

    async def run(self, input_file):
        output_file = self.get_output_file(input_file)

        rows = self._get_input_data(input_file)

        random.seed(time.time_ns())
        random.shuffle(rows)

        write_json(output_file, rows)

        return output_file, rows
