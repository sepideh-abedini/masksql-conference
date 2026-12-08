from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.enc.encryptor import Encryptor
from src.enc.tem.dp_tem_encryptor import DpTemEncryptor
from src.pipeline.stage import provides, requires
from src.pipeline.pipes.new.symb_table import AddSymbolTable
from src.store.dp_repo_new import Datapoint


@requires({"db_schema"})
@provides({"actual_to_symbol"})
class AddSymbolTableDp(AddSymbolTable):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        logger.info(f"Epsilon: {conf.epsilon}")

    def get_per_word_epsilon(self, dp: Datapoint) -> float:
        filtered_schema_links = dp.state.schema_links
        assert filtered_schema_links is not None
        filtered_value_links = dp.state.value_links
        assert filtered_value_links is not None
        all_terms = set(filtered_schema_links.keys()).union(
            set(filtered_value_links.keys())
        )
        num_words = len(all_terms)
        total_epsilon = self.conf.epsilon
        return total_epsilon / num_words

    def _get_encryptor(self, d: Datapoint) -> Encryptor:
        per_word_epsilon = self.get_per_word_epsilon(d)
        return DpTemEncryptor(self.conf, per_word_epsilon)
