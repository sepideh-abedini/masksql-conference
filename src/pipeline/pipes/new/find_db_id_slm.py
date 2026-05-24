import os
import random
import re
from random import choices
from typing import Dict

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchema, DatabaseSchemaRepo
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import requires, provides
from src.prompts.slm_find_db_id_prompt import FIND_DB_ID_SLM
from src.store.dp_repo import Datapoint


@requires({'symbolic_schema', 'symbolic_question'})
@provides({'slm_db_id'})
class FindDbIdSlm(PromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.linking)
        self.schema_repo = DatabaseSchemaRepo(conf.tables_path)
        self.schemas_dict, self.db_ids_dict = self.get_schema_options(conf.schema_options_path)

    def get_synth_schemas(self, synth_tables_path: str) -> Dict[str, DatabaseSchema]:
        schemas = dict()
        for f in os.listdir(synth_tables_path):
            if f.endswith(".yaml"):
                with open(os.path.join(synth_tables_path, f)) as infile:
                    db_id = os.path.basename(f).split(".")[0]
                    yaml_str = infile.read()
                    synth_schema = DatabaseSchema.from_yaml(yaml_str)
                    schemas[db_id] = synth_schema
        return schemas

    def get_schema_options(self, synth_tables_path: str):
        all_dbs = list(self.get_synth_schemas(synth_tables_path).items())
        random.shuffle(all_dbs)
        schemas_dict = dict()
        db_ids_dict = dict()
        for i, db in enumerate(all_dbs):
            db_id = db[0]
            schema = db[1]
            choice = f"{i + 1}"
            schemas_dict[choice] = f"db_id:{db_id}\n{schema.to_yaml()}"
            db_ids_dict[choice] = db_id
        assert set(schemas_dict.keys()) == set(db_ids_dict.keys())
        return schemas_dict, db_ids_dict

    def _process_output(self, dp: Datapoint, output: str):
        idx = f"{extract_num(output)}"
        if idx not in self.db_ids_dict:
            raise RuntimeError(f"Invalid schema idx: {idx}")
        db_id = self.db_ids_dict[idx]
        return db_id

    def _get_prompt(self, dp: Datapoint):
        row = dp.state
        masked_question = row.symbolic_question
        masked_schema = row.symbolic_schema
        options = self.schemas_dict.copy()
        del_options = set()
        for choice, _ in options.items():
            if self.db_ids_dict[choice] == dp.input.db_id:
                del_options.add(choice)
        if len(del_options) != 1:
            raise RuntimeError(f"Invalid db_id: {dp.input.db_id}")
        while len(del_options) < 15:
            del_option = random.choice(list(options.keys()))
            del_options.add(del_option)

        for opt in del_options:
            del options[opt]

        print(f"Options: {len(options)}")

        prompt = FIND_DB_ID_SLM.format(masked_question=masked_question, masked_schema=masked_schema,
                                       schema_options=options, choices_len=len(options),
                                       choices=list(options.keys()))
        return prompt


def extract_num(text):
    match = re.search(r"\b\d+\b", text)
    if match:
        value = int(match.group())
        return value
    return None
