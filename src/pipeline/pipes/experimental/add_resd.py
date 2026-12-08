from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.stage import StateUpdate, requires, provides, PipelineStage
from src.store.dp_repo_new import Datapoint
from src.utils.json_utils import read_json


@provides({'tc_original'})
class AddResd(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        print("Reading RESD from ", conf.resd_path)
        self.resd = read_json(conf.resd_path)

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        for r in self.resd:
            if r['idx'] == d.input.idx:
                tc_original = r['tc_original']
                return {'tc_original': tc_original}
        raise RuntimeError(f"Row with qid = {d.input.idx} not found")
