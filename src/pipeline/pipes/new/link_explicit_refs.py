from typing import Dict

import inflect
from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchema, DatabaseSchemaRepo
from src.pipeline.stage import PipelineStage, requires, provides, StateUpdate
from src.store.dp_repo_new import Datapoint
from src.store.state import State
from src.utils.utils import check_str_punc


def norm(s: str):
    return unform(s).split(":")[1]


def unform(s: str):
    return s.lower().strip("[]").replace("[", "").replace("]", "")


def form(s: str):
    if "." in s:
        t = s.split(".")[0]
        c = s.split(".")[1]
        return f"[{t}].[{c}]"
    else:
        return f"[{s}]"


def same_fk(schema: DatabaseSchema, col_refs: list[str]):
    pks = set()
    graph = dict()
    for col_ref in col_refs:
        t_ref = col_ref.split(".")[0]
        c_ref = col_ref.split(".")[1]
        col_data = schema.tables[form(t_ref)][form(c_ref)]
        if isinstance(col_data, dict):
            if "foreign_key" in col_data:
                fk = unform(col_data["foreign_key"])
                graph[col_ref] = fk
        else:
            return pks

    # If we follow each fk, we should eventually reach the same pk
    for col_ref in col_refs:
        fk = col_ref
        while fk in graph:
            fk = graph[fk]
        pks.add(fk)

    return pks


def extract_used_table(col_refs: list[str], used_tables: set[str]):
    filtered_col_refs = []
    for col_ref in col_refs:
        t_ref = col_ref.split(".")[0]
        table = form(t_ref)
        if table in used_tables:
            filtered_col_refs.append(col_ref)
    return filtered_col_refs


@requires({'schema_items', 'values', 'schema_links'})
@provides({'schema_links', 'explicit_links'})
class LinkExplicitRefs(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.schema_repo = DatabaseSchemaRepo(conf.tables_path, conf.database_dir)
        self.engine = inflect.engine()
        self.total = 0

    def get_ref_vars(self, ref: str):
        if "." not in ref:
            t_ref = ref.split(".")[0]
        else:
            t_ref = ref.split(".")[0]
        t_ref_vars = [t_ref]
        if self.engine.plural_noun(t_ref):
            t_ref_vars.append(self.engine.plural_noun(t_ref))
        if self.engine.singular_noun(t_ref):
            t_ref_vars.append(self.engine.singular_noun(t_ref))

        if "." not in ref:
            return t_ref_vars
        else:
            c_ref = ref.split(".")[1]
            vars = []
            for t_ref_var in t_ref_vars:
                vars.append(f"{t_ref_var}.{c_ref}")
            return vars

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        row = d.state
        question = d.input.question
        db_id = d.input.db_id
        schema = self.schema_repo.dbs[db_id]
        schema_items = row.schema_items
        refs = list(map(norm, schema_items))
        refs = sorted(refs, key=len, reverse=True)
        refs = list(filter(lambda i: "*" not in i, refs))
        if len(refs) != len(set(refs)):
            logger.warning("Duplicate schema items found!")

        links = dict()

        # Simple links
        for ref in refs:
            ref_vars = self.get_ref_vars(ref)
            for var in ref_vars:
                if check_str_punc(question, var):
                    links[var] = form(ref)
                    break

        # Used table
        used_tables = set()
        for link in links.values():
            if "." not in link:
                used_tables.add(link)
            else:
                used_tables.add(link.split(".")[0])

        col_refs = list(filter(lambda i: "." in i, refs))

        col_ref_links = dict()

        for col_ref in col_refs:
            c = col_ref.split(".")[1]
            if check_str_punc(question, c):
                col_ref_links.setdefault(c, []).append(col_ref)

        for term, col_refs in col_ref_links.items():
            if len(col_refs) > 1:
                keys = same_fk(schema, col_refs)
                if len(keys) == 1:
                    links[term] = form(list(keys)[0])
                else:
                    filtered_refs = extract_used_table(col_refs, used_tables)
                    if len(filtered_refs) == 1:
                        logger.info(f"Found singular used col for {term}: {col_refs}")
                        links[term] = form(filtered_refs[0])
                    else:
                        logger.debug(f"No singular refs found for {term}: {col_refs}, skipping")
                        continue
            else:
                col_ref = col_refs[0]
                links[term] = form(col_ref)

        links = {k: f"COLUMN:{v}" if "." in v else f"TABLE:{v}" for k, v in links.items()}

        update = {
            'explicit_links': links,
            'schema_links': row.schema_links | links
        }
        return update
