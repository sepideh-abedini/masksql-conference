import copy
import os
from pathlib import Path
from typing import Dict

from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchema
from src.old.pad_alg import compute_value_mapping, ColCoverCalc, seq_covers
from src.old.schema_padder import SchemaPadder
from src.pipeline.stage import PipelineStage
from src.store.dp_repo import Datapoint


class Padder(PipelineStage):
    def __init__(self, conf: ExperimentConfig, schema_options_path):
        super().__init__(conf)
        # self.schema_repo = DatabaseSchemaRepo(tables_path)
        self.schema_options = self.read_schemas(schema_options_path)
        self.c = self.calc_cover()

    def read_schemas(self, schemas_path) -> dict[str, DatabaseSchema]:
        repo = dict()
        for p in os.listdir(schemas_path):
            if p.endswith(".yaml"):
                schema_path = os.path.join(schemas_path, p)
                with open(schema_path) as file:
                    data = file.read()
                    schema = DatabaseSchema.from_yaml(data)
                    repo[Path(p).stem] = schema
        return repo

    def build_resd_schema(self, schema_items):
        schema = dict()
        for item in schema_items:
            if "TABLE:" in item:
                table_name = item.split("TABLE:")[1]
                if table_name not in schema:
                    schema[table_name] = []
            if "COLUMN:" in item:
                col_ref = item.split("COLUMN:")[1]
                table_name = col_ref.split(".")[0]
                col_name = col_ref.split(".")[1]
                if table_name not in schema:
                    schema[table_name] = []
                if "*" in col_name:
                    continue
                schema[table_name].append(col_name)
        return schema

    def calc_cover(self) -> list[int]:
        schemas = self.schema_options
        structs = list(map(lambda s: s.struct, schemas.values()))
        col_seqs = list(map(lambda s: s.col_seq, structs))
        col_calc = ColCoverCalc(10, 5)
        c = col_calc.calc_cover_seq_offset(col_seqs, 5, 4)
        return c

    def pad_schema(self, schema: DatabaseSchema):
        s = schema.col_seq

        update_pairs, new_tables = compute_value_mapping(s, self.c)

        padder = SchemaPadder()
        updated_schema = copy.copy(schema)
        avail_tables = set(updated_schema.tables.keys())
        while len(update_pairs) > 0:
            (before, after) = update_pairs[0]
            for table in avail_tables:
                cols = updated_schema.tables[table]
                if len(cols) == before:
                    padder.add_cols(updated_schema, table, after)
                    update_pairs.remove((before, after))
                    avail_tables.remove(table)
                    break

        for cols in new_tables:
            padder.add_table(updated_schema, cols)
        return updated_schema

    async def _process_internal(self, d: Datapoint) -> Datapoint:
        row = d.state
        db_id = d.input['db_id']
        schema = DatabaseSchema.from_yaml(row['schema'])
        row['orig_schema'] = schema.to_yaml()
        orig_seq = schema.col_seq
        cover = sorted(self.c)
        if seq_covers(orig_seq, cover):
            padded_schema = self.pad_schema(schema)
        else:
            padded_schema = schema
            logger.warning(f"{cover} doesnt cover {orig_seq}, skipping!")
        pad_seq = padded_schema.col_seq
        row['schema'] = padded_schema.to_yaml()
        logger.debug("#" * 50 + "Padding" + "#" * 50)
        logger.debug(f"QIDX: {d.idx}")
        logger.debug(f"Before: {orig_seq}")
        logger.debug(f"After: {pad_seq}")
        logger.debug(f"Cover: {cover}")
        logger.debug(f"COVERED: {cover == pad_seq}\n")
        return d

        # schema_items = row['schema_items']
        # orig_schema = self.schema_repo.dbs[db_id]
        # filt_schema = DatabaseSchema.from_yaml(row['schema'])
        # seq = filt_schema.col_seq
        # value_pairs = compute_value_mapping(seq, cover)
        # # for table, cols in filt_schema.tables.items():
        #     # for (before, after) in value_pairs:
        #     #     if len(cols) == before:
        #
        # if not seq_covers(seq, cover):
        #     print("#" * 100)
        #     print("NOT COVERING!!!!!!!!!!!!!!!!")
        #     # print(row['question'])
        #     # print(len(schema_items))
        #     resd_schema = self.build_resd_schema(schema_items)
        #     # print("TABLES:", len(resd_schema))
        #     print("RESD COLS:", sorted(list(map(len, resd_schema.values()))))
        #     # print("ORIG TABLES:", len(orig_schema.tables))
        #     print("ORIG COLS:", orig_schema.col_seq)
        #     # print("FILT TABLES:", len(filt_schema.tables))
        #     print(row['db_id'])
        #     print("FILT COLS:", filt_schema.col_seq)
        #     print("Cover:", cover)
        #     # print(max(filt_schema.col_seq))
        return row
