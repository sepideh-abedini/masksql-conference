from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.sqlite_facade import SqliteFacade
from src.pipeline.stage import PipelineStage, provides, requires, StateUpdate
from src.store.dp_repo_new import Datapoint


def round_nums(res):
    if res is None:
        return res
    result = []
    for row in res:
        vals = []
        for v in row:
            if isinstance(v, (int, float)):
                v = round(v, 6)
            vals.append(v)
        result.append(tuple(vals))
    return result


def lower_strs(res: list[tuple]):
    if res is None:
        return res
    result = []
    for row in res:
        vals = []
        for v in row:
            if isinstance(v, str):
                v = v.lower()
            vals.append(v)
        result.append(tuple(vals))
    return result


def normalize_res(res):
    normalizers = [round_nums, lower_strs]
    for normalizer in normalizers:
        res = normalizer(res)
    return res


@requires({'pred_sql'})
@provides({'exec_acc', 'gold_res', 'pred_res', 'pred_err'})
class CalcExecAcc(PipelineStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf)
        self.dbf = SqliteFacade(conf.database_dir)
        self.count = 0

    def compare(self, gold_res, pred_res):
        if gold_res and gold_res == pred_res:
            acc = 1
        else:
            acc = 0
        return acc

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        row = d.state
        gold = d.input.query
        pred = row.pred_sql
        db_id = d.input.db_id
        self.count += 1
        try:
            gold_res, gold_err = self.dbf.execute_with_timeout(db_id, gold, 5)
            pred_res, err = self.dbf.execute_with_timeout(db_id, pred, 5)
            gold_res = normalize_res(gold_res)
            pred_res = normalize_res(pred_res)
            logger.trace(f"Query executed {d.idx}")
            if gold_res is None or gold_err is not None:
                logger.error(f"Gold is wrong for {d.idx}!")
                # raise RuntimeError()
                acc = 0
            else:
                acc = self.compare(gold_res, pred_res)
            updates = {
                "exec_acc": acc,
                "gold_res": gold_res[:20] if gold_res else gold_err,
                "pred_res": pred_res[:20] if pred_res else pred_res,
                "pred_err": err
            }
            return updates
        except Exception as e:
            logger.info(f"Query execution failed!: {d.idx}")
            raise e
