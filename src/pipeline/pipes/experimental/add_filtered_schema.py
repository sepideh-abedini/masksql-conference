from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchemaRepo, DatabaseSchema
from src.pipeline.stage import StateUpdate, PipelineStage, provides, requires
from src.store.dp_repo import Datapoint


@requires({'schema_items'})
@provides({'db_schema'})
class AddFilteredSchema(PipelineStage):

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.schema_repo = DatabaseSchemaRepo(conf.tables_path)

    async def _process_internal(self, d: Datapoint) -> StateUpdate:
        row = d.state
        schema = self.schema_repo.dbs[d.input.db_id]
        schema_items = row.schema_items
        filtered_schema = filter_schema(schema, schema_items)
        return {
            'db_schema': filtered_schema.to_yaml(),
        }


def filter_schema(schema: DatabaseSchema, schema_items: list[str], include_fks: bool = True):
    columns = set()
    for item in schema_items:
        item_ref = item.split(":")[1]
        if "[*]" in item_ref:
            continue
        if item.split(":")[0] == "COLUMN":
            columns.add(item_ref)

    main_tables = set()
    for item in schema_items:
        if "TABLE:" in item:
            main_tables.add(item.split("TABLE:")[1])
    for col_ref in list(columns):
        table_name = col_ref.split(".")[0]
        main_tables.add(table_name)
        col_name = col_ref.split(".")[1]
        col_data = schema.tables[table_name][col_name]
        if isinstance(col_data, dict) and "foreign_key" in col_data:
            fk_ref = col_data["foreign_key"]
            columns.add(fk_ref)

    # join_tables = get_join_tables(schema, main_tables)
    join_tables = []

    filtered_schema = DatabaseSchema()
    all_tables = main_tables.union(join_tables)
    for table in all_tables:
        filtered_schema.tables[table] = dict()

    for table_name, table_columns in schema.tables.items():
        if table_name in filtered_schema.tables:
            filtered_table_columns = filtered_schema.tables[table_name]
        else:
            filtered_table_columns = dict()
        for col_name, col_data in table_columns.items():
            if f"{table_name}.{col_name}" in columns:
                if not include_fks and isinstance(col_data, dict) and (
                        "primary_key" in col_data or "foreign_key" in col_data):
                    continue
                filtered_table_columns[col_name] = col_data
            if isinstance(col_data, dict) and "primary_key" in col_data and (table_name in main_tables):
                filtered_table_columns[col_name] = col_data
                while isinstance(col_data, dict) and "foreign_key" in col_data:
                    ref = col_data['foreign_key']
                    ref_table = ref.split(".")[0]
                    ref_col = ref.split(".")[1]
                    filtered_schema.tables.setdefault(ref_table, dict())[ref_col] = schema.tables[ref_table][ref_col]
                    col_data = schema.tables[ref_table][ref_col]
            if isinstance(col_data, dict) and "foreign_key" in col_data:
                ref = col_data['foreign_key']
                ref_table = ref.split(".")[0]
                ref_col = ref.split(".")[1]
                if table_name in all_tables and ref_table in all_tables:
                    filtered_table_columns[col_name] = col_data
                    filtered_schema.tables[ref_table][ref_col] = schema.tables[ref_table][ref_col]
        if len(filtered_table_columns) > 0:
            filtered_schema.tables[table_name] = filtered_table_columns

    # for table_name, table_columns in filtered_schema.tables.items():
    #     for col_name, col_data in table_columns.items():
    #         if isinstance(col_data, dict) and "foreign_key" in col_data:
    #             ref = col_data['foreign_key']
    #             ref_table = ref.split(".")[0]

    return filtered_schema
