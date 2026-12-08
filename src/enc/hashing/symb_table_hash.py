from src.enc.encryptor import Encryptor
from src.enc.hashing.hash_encryptor import HashEncryptor
from src.pipeline.pipes.new.symb_table import AddSymbolTable
from src.store.dp_repo_new import Datapoint


class AddSymbolTableHash(AddSymbolTable):
    def _get_encryptor(self, d: Datapoint) -> Encryptor:
        return HashEncryptor()
