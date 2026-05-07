from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.db.sqlite_facade import SqliteFacade
from src.pipeline.stage import PipelineStage
from src.store.dp_repo import Datapoint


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


class CalcExecAcc(PipelineStage):
    def __init__(self, conf: ExperimentConfig, database_dir: str, prop="pred_sql"):
        super().__init__(conf)
        self.dbf = SqliteFacade(database_dir)
        self.prop = prop
        self.count = 0

    def compare(self, gold_res, pred_res):
        if gold_res and gold_res == pred_res:
            acc = 1
        else:
            acc = 0
        return acc

    async def _process_internal(self, d: Datapoint) -> Datapoint:
        row = d.state
        gold = d.input['query']
        pred = row.get(self.prop, "")
        db_id = d.input['db_id']
        self.count += 1
        try:
            gold_res, gold_err = self.dbf.exec_query_sync(db_id, gold)
            pred_res, err = self.dbf.exec_query_sync(db_id, pred)
            gold_res = round_nums(gold_res)
            pred_res = round_nums(pred_res)
            if gold_res is None or gold_err is not None:
                logger.error(f"Gold is wrong for {d.idx}!")
                # raise RuntimeError()
                acc = 0
            else:
                acc = self.compare(gold_res, pred_res)
            row['eval'] = {
                "acc": acc,
                "gold": gold_res[:20] if gold_res else gold_err,
                "pred": pred_res[:20] if pred_res else pred_res,
                "pred_err": err
            }
            return d
        except Exception as e:
            logger.info(f"Query execution failed!: {d.idx}")
            raise e
