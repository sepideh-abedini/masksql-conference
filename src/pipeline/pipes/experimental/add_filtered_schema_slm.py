from itertools import combinations
from loguru import logger

import networkx as nx

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchemaRepo, DatabaseSchema
from src.pipeline.stage import StateUpdate, PipelineStage, provides, requires
from src.store.dp_repo_new import Datapoint


def filter_schema_tables(schema: DatabaseSchema, schema_items: list[str], tables: list[str]):
    columns = set()
    for item in schema_items:
        item_ref = item.split(":")[1]
        if "[*]" in item_ref:
            continue
        if item.split(":")[0] == "COLUMN":
            columns.add(item_ref)

    res = DatabaseSchema()
    for t, cols in schema.tables.items():
        if t not in tables:
            continue
        res.tables[t] = dict()
        for c, cd in cols.items():
            if f"{t}.{c}" in columns:
                res.tables[t][c] = cd
            elif isinstance(cd, dict):
                if "foreign_key" in cd:
                    ref = cd['foreign_key']
                    ref_table = ref.split(".")[0]
                    ref_col = ref.split(".")[1]
                    if ref_table in tables:
                        res.tables[t][c] = cd
                        # res.tables[ref_table][ref_col] = schema.tables[ref_table][ref_col]
                elif "primary_key" in cd:
                    res.tables[t][c] = cd
    return res


@requires({'db_schema'})
@provides({'filtered_db_schema', 'unfiltered_db_schema'})
class AddFilteredSchemaSlm(PipelineStage):

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.schema_repo = DatabaseSchemaRepo(conf.tables_path, conf.database_dir)

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        row = d.state
        schema_items = d.state.schema_items
        schema = self.schema_repo.dbs[d.input.db_id]
        filtered_extra_join_tables = row.filtered_extra_join_tables
        if filtered_extra_join_tables is None:
            filtered_schema = schema
        else:
            extra_join_tables = set(row.extra_join_tables)
            schema_tables = set(schema.tables.keys())
            filtered_extra_join_tables = set(filtered_extra_join_tables)
            filtered_tables = schema_tables.difference(extra_join_tables).union(filtered_extra_join_tables)
            logger.debug(
                f"Tables filtering:\nschema tables:{schema_tables}\nextra tables: {extra_join_tables}\nfiltered extra tables:{filtered_extra_join_tables}\nfiltered_tables:{filtered_tables}")
            filtered_schema = filter_schema_tables(schema, schema_items, list(filtered_tables))
        return {
            'unfiltered_db_schema': schema.to_yaml(),
            'filtered_db_schema': filtered_schema.to_yaml()
        }
