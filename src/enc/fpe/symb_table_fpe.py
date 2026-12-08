from src.enc.encryptor import Encryptor
from src.enc.fpe.fpe_encryptor import FpeEncryptor
from src.pipeline.pipes.new.symb_table import AddSymbolTable
from src.store.dp_repo_new import Datapoint


class AddSymbolTableFpe(AddSymbolTable):
    def _get_encryptor(self, d: Datapoint) -> Encryptor:
        return FpeEncryptor(self.conf)
