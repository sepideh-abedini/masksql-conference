import re

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.stage import PipelineStage, requires, provides, StateUpdate
from src.store.dp_repo_new import Datapoint
from src.store.state import State


def split_to_words(s):
    return [w.lower() for w in re.split(r'[^a-zA-Z0-9]+', s) if w]


def get_n_grams(s, lower=1, upper=5):
    words = s.split()
    ngrams = [' '.join(words[i:i + n]) for n in range(lower, upper + 1) for i in range(len(words) - n + 1)]
    return ngrams


@requires({'schema_links', 'value_links'})
@provides({'db_id_refs', 'schema_links', 'value_links'})
class LinkDbId(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        row = d.state
        db_id = d.input.db_id
        question = d.input.question
        schema_links = row.schema_links
        value_links = row.value_links

        refs = []

        db_id_words = split_to_words(db_id)
        for ng in get_n_grams(question):
            ng_words = split_to_words(ng)
            if ng_words == db_id_words:
                refs.append(ng)

        for ref in refs:
            for key in list(value_links.keys()):
                if ref.lower() == key.lower():
                    if key in value_links:
                        del value_links[key]
                if db_id_words == split_to_words(key):
                    if key in value_links:
                        del value_links[key]

        updates = {'db_id_refs': refs, 'schema_links': schema_links, 'value_links': value_links}
        return updates
