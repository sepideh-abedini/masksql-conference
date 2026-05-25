import os
import re
from typing import Dict

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchemaRepo, DatabaseSchema
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import requires, provides
from src.prompts.scramble_links_prompt import SCRAMBLE_LINKS_PROMPT
from src.store.dp_repo import Datapoint
from src.utils.llm_util import extract_object


@requires({'symbolic_question', 'slm_db_id', 'masked_terms'})
@provides({'scrambled_links'})
class ScrambleLinks(PromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.linking)
        self.schemas = self.get_synth_schemas(conf.schema_options_path)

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

    def _process_output(self, dp: Datapoint, output: str):
        scrambled_dict = extract_object(output)
        return scrambled_dict

    def _get_prompt(self, dp: Datapoint):
        row = dp.state
        masked_question = row.symbolic_question
        db_id = row.slm_db_id
        masked_terms = row.masked_terms
        if db_id not in self.schemas:
            raise RuntimeError(f"Invalid db_id: {db_id}")
        schema = self.schemas[db_id]
        masked_symbols = list(set((masked_terms.values())))
        output_template = {s: "?" for s in masked_symbols}
        prompt = SCRAMBLE_LINKS_PROMPT.format(masked_question=masked_question, schema=schema,
                                              output_template=output_template)
        return prompt


def extract_num(text):
    match = re.search(r"\b\d+\b", text)
    if match:
        value = int(match.group())
        return value
    return None
