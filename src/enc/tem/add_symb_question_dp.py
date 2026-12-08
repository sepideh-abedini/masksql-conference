from src.conf.expr_conf_tpl import ExperimentConfig
from src.enc.encryptor import Encryptor
from src.enc.tem.dp_tem_encryptor import DpTemEncryptor
from src.pipeline.pipes.new.add_symb_question import AddSymbolicQuestion
from src.store.dp_repo_new import Datapoint


class AddSymbolicQuestionDp(AddSymbolicQuestion):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)

    def get_per_word_epsilon(self, d: Datapoint) -> float:
        schema_links = d.state.schema_links
        assert schema_links is not None
        filtered_schema_links = schema_links
        updated_schema_links = self.add_tables_of_columns(
            schema_links, filtered_schema_links
        )
        filtered_value_links = d.state.value_links
        assert filtered_value_links is not None
        all_terms = set(updated_schema_links.keys()).union(
            set(filtered_value_links.keys())
        )
        num_words = len(all_terms)
        total_epsilon = self.conf.epsilon
        return total_epsilon / num_words

    def _get_encryptor(self, d: Datapoint) -> Encryptor:
        per_word_epsilon = self.get_per_word_epsilon(d)
        return DpTemEncryptor(self.conf, per_word_epsilon)
