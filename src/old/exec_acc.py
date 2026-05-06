from loguru import logger

from src.pipe.processor.list_transformer import JsonListTransformer
from src.pipe.sqlite_facade import SqliteFacade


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


class CalcExecAcc(JsonListTransformer):
    def __init__(self, database_dir, prop="pred_sql"):
        super().__init__(True)
        self.dbf = SqliteFacade(database_dir)
        self.prop = prop
        self.count = 0

    def compare(self, gold_res, pred_res):
        if gold_res and gold_res == pred_res:
            acc = 1
        else:
            acc = 0
        return acc

    async def _process_row(self, row):
        gold = row['query']
        pred = row[self.prop]
        db_id = row['db_id']
        self.count += 1
        try:
            gold_res, gold_err = self.dbf.exec_query_sync(db_id, gold)
            pred_res, err = self.dbf.exec_query_sync(db_id, pred)
            gold_res = round_nums(gold_res)
            pred_res = round_nums(pred_res)
            if gold_res is None or gold_err is not None:
                logger.error("Gold is wrong!")
                raise RuntimeError()
            acc = self.compare(gold_res, pred_res)
            row['eval'] = {
                "acc": acc,
                "gold": gold_res[:20] if gold_res else gold_err,
                "pred": pred_res[:20] if pred_res else pred_res,
                "pred_err": err
            }
            # logger.info(f"Query executed successfully!: {row['idx']}")
            return row
        except Exception as e:
            logger.info(f"Query execution failed!: {row['idx']}")
            raise e
