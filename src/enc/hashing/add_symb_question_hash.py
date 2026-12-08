from src.conf.expr_conf_tpl import ExperimentConfig
from src.enc.encryptor import Encryptor
from src.enc.hashing.hash_encryptor import HashEncryptor
from src.pipeline.pipes.new.add_symb_question import AddSymbolicQuestion
from src.store.dp_repo_new import Datapoint


class AddSymbolicQuestionHash(AddSymbolicQuestion):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)

    def _get_encryptor(self, d: Datapoint) -> Encryptor:
        return HashEncryptor()
