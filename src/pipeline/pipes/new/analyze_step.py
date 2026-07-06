from src.conf.expr_conf_tpl import ExperimentConfig
from src.pipeline.pipes.llm.prompt_stage import PromptStage
from src.pipeline.stage import requires, provides, StateUpdate
from src.store.dp_repo import Datapoint


@requires({'pred_sql', 'gold_res'})
@provides({'analysis'})
class AnalyzeStep(PromptStage):
    def __init__(self, conf: ExperimentConfig):
        super().__init__(conf, conf.models.sql_gen)

    def _process_output(self, dp: Datapoint, output: str):
        return output

    def _get_prompt(self, dp: Datapoint):
        row = dp.state
        pred_sql = row.pred_sql
        gold_sql = dp.input.query
        gold_res = dp.state.gold_res[:50]
        pred_err = dp.state.pred_err
        pred_res = row.pred_res[:50] if row.pred_res is not None else []
        prompt = f"""
        In one sentence, explain the error in the following SQL query:
        
        Wrong SQL: {pred_sql} 
        Correct SQL: {gold_sql}
        Wrong SQL Error: {pred_err}
        Wrong SQL Result: {pred_res}
        Correct SQL Result: {gold_res}
        
        Error Explanation:
        """
        return prompt

    async def _process_internal_single(self, d: Datapoint) -> StateUpdate:
        ea = d.state.exec_acc
        if ea == 1:
            return {'analysis': ""}
        return await super()._process_internal_single(d)
