from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.attack.token_recon_attack_prompt import TRA_TOPK_PROMPT
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import provides, requires
from src.store.dp_repo_new import Datapoint
from src.utils.llm_util import extract_json

TOP_K = 5


@requires({'symbolic_question', 'symbolic_schema', 'symbol_to_actual_list'})
@provides({'tra_topk_dict'})
class TokenReconAttackTopK(PromptStage):
    track = False

    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.attack)

    def _process_output(self, dp: Datapoint, output: str) -> dict:
        result = extract_json(output)
        if result is None:
            raise RuntimeError("Invalid token reconstruction attack output", output)
        return result

    def _get_prompt(self, dp: Datapoint) -> str:
        symbols = dp.state.symbol_to_actual_list
        output_template = {symbol: ["?"] * TOP_K for symbol in symbols}
        return TRA_TOPK_PROMPT.format(
            question=dp.state.symbolic_question,
            schema=dp.state.symbolic_schema,
            output_template=output_template,
            top_k=TOP_K,
        )
