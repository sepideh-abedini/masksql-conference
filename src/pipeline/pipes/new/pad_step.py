import copy
import os
from pathlib import Path
from typing import Dict

from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchema
from src.old.pad_alg import compute_value_mapping, ColCoverCalc, seq_covers
from src.old.schema_padder import SchemaPadder
from src.pipeline.stage import PipelineStage, provides, requires, StateUpdate
from src.store.dp_repo import Datapoint


@requires({'db_schema'})
@provides({'db_schema', 'db_schema_orig'})
class Padder(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        # self.schema_repo = DatabaseSchemaRepo(tables_path)
        self.schema_options = self.read_schemas(conf.schema_options_path)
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

    async def _process_internal(self, d: Datapoint) -> StateUpdate:
        row = d.state
        schema = DatabaseSchema.from_yaml(row.db_schema)
        db_schema_orig = schema.to_yaml()
        orig_seq = schema.col_seq
        cover = sorted(self.c)
        if seq_covers(orig_seq, cover):
            padded_schema = self.pad_schema(schema)
        else:
            padded_schema = schema
            logger.warning(f"{cover} doesnt cover {orig_seq}, skipping!")
        updates = {
            'db_schema': padded_schema.to_yaml(),
            'db_schema_orig': db_schema_orig,
        }
        return updates
