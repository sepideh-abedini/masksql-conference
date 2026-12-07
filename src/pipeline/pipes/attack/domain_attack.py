import random

from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.attack.domain_attack_prompt import DOMAIN_ATTACK_PROMPT
from src.pipeline.pipes.llm.batch_prompt_stage import BatchPromptStage
from src.pipeline.stage import provides
from src.store.dp_repo_new import Datapoint
from src.utils.json_utils import read_json
from src.utils.llm_util import extract_object

TOP_K = 5


@provides({'domain_attack'})
class DomainAttack(BatchPromptStage):
    track = False

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.attack)
        tables = read_json(conf.all_tables_path)
        self.domains = sorted({t["domain"] for t in tables})

    def _get_prompt(self, dps: list[Datapoint]) -> str:
        domains = list(self.domains)
        random.shuffle(domains)
        return DOMAIN_ATTACK_PROMPT.format(
            domains=domains,
            masked_questions=[d.state.symbolic_question for d in dps],
            masked_schemas=[d.state.symbolic_schema for d in dps],
            output_size=len(dps),
            top_k=TOP_K,
        )

    def random_guesses(self) -> list[str]:
        return random.sample(self.domains, k=TOP_K)

    def valid_guesses(self, guesses) -> list[str]:
        if not isinstance(guesses, list):
            logger.warning(f"Invalid domain guesses: {guesses}")
            return self.random_guesses()
        valid = [g for g in guesses if g in self.domains][:TOP_K]
        if not valid:
            logger.warning(f"No valid domain in guesses: {guesses}")
            return self.random_guesses()
        return valid

    def _process_output(self, dps: list[Datapoint], output: str) -> list[list[str]]:
        answers = extract_object(output)
        if isinstance(answers, dict) and len(answers) == 1:
            answers = next(iter(answers.values()))
        if not isinstance(answers, list) or len(answers) != len(dps):
            raise RuntimeError(f"Wrong number of answers for {len(dps)} datapoints", output)
        return [self.valid_guesses(guesses) for guesses in answers]
