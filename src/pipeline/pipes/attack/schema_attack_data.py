import random
from typing import Dict

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchema
from src.pipeline.pipes.attack.schema_attack_multi_choice_chunked_with_masked_schema import SCHEMA_ATTACK_PROMPT
from src.pipeline.pipes.llm.batch_prompt_stage import BatchPromptStage, T
from src.pipeline.stage import provides
from src.store.dp_repo_new import Datapoint
from src.utils.llm_util import extract_object
from loguru import logger
import os


@provides({"schema_attack"})
class SchemaAttack(BatchPromptStage):
    track = False

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, model=conf.models.attack)
        self.schema_options_path = conf.schema_options_path

    def read_schemas(self) -> Dict[str, DatabaseSchema]:
        schemas = dict()
        for f in os.listdir(self.schema_options_path):
            if f.endswith(".yaml"):
                with open(os.path.join(self.schema_options_path, f)) as infile:
                    db_id = os.path.basename(f).split(".")[0]
                    yaml_str = infile.read()
                    synth_schema = DatabaseSchema.from_yaml(yaml_str)
                    schemas[db_id] = synth_schema
        return schemas

    def get_schema_options(self):
        schemas_dict = dict()
        db_id_to_choice = dict()
        schemas = self.read_schemas()
        for i, db_id in enumerate(schemas.keys()):
            schema = schemas[db_id]
            choice = f"{i + 1}"
            schemas_dict[choice] = f"db_id:{db_id}\n{schema.to_yaml()}"
            db_id_to_choice[db_id] = choice
        return schemas_dict, db_id_to_choice

    def _process_output(self, dps: list[Datapoint], output: str) -> list[T]:
        masked_questions = list(map(lambda d: d.state.symbolic_question, dps))
        schema_options, db_id_to_choice = self.get_schema_options()
        answers = extract_object(output)
        if len(answers) != len(masked_questions):
            raise RuntimeError(f"Wrong number of answers: {len(answers)} != {len(masked_questions)}", output)
        results = []
        for answer, dp in zip(answers, dps):
            try:
                attacker_choice = int(answer)
            except Exception as e:
                attacker_choice = random.randint(1, len(schema_options))
                logger.warning(f"Answer is not valid: {answer} -> {output}")
            gold_choice = db_id_to_choice[dp.input.db_id]
            results.append({"attacker_choice": attacker_choice, "gold_choice": gold_choice})
        return results

    def _get_prompt(self, dps: list[Datapoint]) -> str:
        schema_options, _ = self.get_schema_options()
        masked_questions = list(map(lambda d: d.state.symbolic_question, dps))
        masked_schemas = list(map(lambda d: d.state.symbolic_schema, dps))
        assert all([schema is not None for schema in masked_schemas])
        choices = schema_options.keys()
        output_format = ["?" for _ in masked_questions]
        prompt = SCHEMA_ATTACK_PROMPT.format(masked_questions=masked_questions,
                                             masked_schemas=masked_schemas,
                                             schema_options=schema_options,
                                             choices=choices,
                                             choices_len=len(choices),
                                             output_format=output_format,
                                             output_size=len(output_format))
        return prompt
