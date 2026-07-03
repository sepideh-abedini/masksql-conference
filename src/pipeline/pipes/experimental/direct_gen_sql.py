import re

from loguru import logger

from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.experimental.direct_sql_gen_prompt import DIRECT_SQL_GEN_PROMPT
from src.pipeline.pipes.experimental.direct_sql_gen_prompt_calib import DIRECT_SQL_GEN_PROMPT_CALIB
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import provides, requires
from src.store.dp_repo import Datapoint


def extract_sql(output):
    output = output.strip()
    output = output.strip("\"")
    sql = "SELECT"
    if output.startswith("SELECT"):
        sql = output
    elif "```sql" in output:
        res = re.findall(r"```sql([\s\S]*?)```", output)
        if len(res) > 0:
            sql = res[0]
    elif "```" in output:
        res = re.findall(r"```([\s\S]*?)```", output)
        if len(res) > 0:
            sql = res[0]
    elif "`" in output:
        res = re.findall(r"`([\s\S]*?)`", output)
        if len(res) > 0:
            sql = res[0]
    else:
        logger.error(f"Failed to extract sql from output: {output}")
    sql = sql.strip()
    sql = sql.replace("\n", " ")
    return sql


@requires({'db_schema'})
@provides({'pred_sql'})
class DirectGenSql(PromptStage):
    def __init__(self, conf: ExperimentConfig):
        if conf.direct == "slm":
            model = conf.models.linking
        elif conf.direct == "llm":
            model = conf.models.sql_gen
        else:
            raise ValueError(f"Invalid direct mode: {conf.direct}")
        super().__init__(conf, model)

    def _process_output(self, row, output):
        return extract_sql(output)

    def _get_prompt(self, dp: Datapoint) -> str:
        question = dp.input.question
        schema = dp.state.db_schema
        return DIRECT_SQL_GEN_PROMPT_CALIB.format(question=question, schema=schema)
