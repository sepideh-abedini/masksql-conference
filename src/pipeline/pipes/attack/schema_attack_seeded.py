import os
import random

from loguru import logger
from tenacity import retry, retry_if_exception_type, stop_after_attempt

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.schema_repo import DatabaseSchema
from src.pipeline.pipes.attack.schema_attack_seeded_prompt import SCHEMA_ATTACK_PROMPT
from src.pipeline.pipes.llm.batch_prompt_stage import BatchPromptStage
from src.pipeline.stage import StateUpdate, provides
from src.store.dp_repo_new import Datapoint
from src.utils.llm_util import extract_object


class AnswerCountError(RuntimeError):
    pass


@provides({'schema_attack'})
class SchemaAttackSeededOptions(BatchPromptStage):
    track = False

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.attack)
        self.schemas = self.read_schemas(conf.schema_options_path)

    @staticmethod
    def read_schemas(path: str) -> dict[str, DatabaseSchema]:
        schemas = dict()
        for f in sorted(os.listdir(path)):
            if f.endswith(".yaml"):
                with open(os.path.join(path, f)) as infile:
                    schemas[f.split(".")[0]] = DatabaseSchema.from_yaml(infile.read())
        return schemas

    def get_schema_options(self, dps: list[Datapoint]) -> tuple[dict[str, str], dict[str, str]]:
        first_order = min(d.order for d in dps)
        rng = random.Random(f"{self.conf.seed}-{first_order}")
        options = {d.input.db_id: f"{d.state.db_schema}" for d in dps}
        pool = list(self.schemas)
        rng.shuffle(pool)
        for db_id in pool:
            if len(options) == self.conf.schema_options_limit:
                break
            options.setdefault(db_id, self.schemas[db_id].to_yaml())
        db_ids = sorted(options)
        rng.shuffle(db_ids)
        choices = {str(i + 1): f"db_id:{db_id}\n{options[db_id]}" for i, db_id in enumerate(db_ids)}
        db_id_to_choice = {db_id: str(i + 1) for i, db_id in enumerate(db_ids)}
        return choices, db_id_to_choice

    def _get_prompt(self, dps: list[Datapoint]) -> str:
        choices, _ = self.get_schema_options(dps)
        questions = [d.state.symbolic_question for d in dps]
        return SCHEMA_ATTACK_PROMPT.format(
            masked_questions=questions,
            masked_schemas=[d.state.symbolic_schema for d in dps],
            schema_options=choices,
            choices=choices.keys(),
            choices_len=len(choices),
            output_format=["?"] * len(questions),
            output_size=len(questions),
        )

    def random_answers(self, dps: list[Datapoint]) -> list[dict]:
        logger.warning(f"Retries exhausted, using random answers for {len(dps)} datapoints")
        return [{"attacker_choice": random.randint(1, self.conf.schema_options_limit)} for _ in dps]

    @retry(
        retry=retry_if_exception_type(AnswerCountError),
        stop=stop_after_attempt(10),
        retry_error_callback=lambda state: state.args[0].random_answers(state.args[1]),
    )
    async def _prompt_llm(self, dps: list[Datapoint], prompt: str) -> list[dict]:
        return await super()._prompt_llm(dps, prompt)

    def _process_output(self, dps: list[Datapoint], output: str) -> list[dict]:
        answers = extract_object(output)
        if not isinstance(answers, list) or len(answers) != len(dps):
            raise AnswerCountError(f"Wrong number of answers for {len(dps)} datapoints", output)
        results = []
        for answer in answers:
            try:
                choice = int(answer)
            except (TypeError, ValueError):
                logger.warning(f"Invalid answer: {answer}")
                choice = random.randint(1, self.conf.schema_options_limit)
            results.append({"attacker_choice": choice})
        return results

    async def _process_internal_batch(self, dps: list[Datapoint], batch_index: int) -> list[StateUpdate]:
        prompt = self._get_prompt(dps)
        _, db_id_to_choice = self.get_schema_options(dps)
        results = await self._prompt_llm(dps, prompt)
        for result, dp in zip(results, dps):
            result["gold_choice"] = db_id_to_choice[dp.input.db_id]
            result["candidate_db_ids"] = list(db_id_to_choice)
        return [{self.prop_name: res} for res in results]
