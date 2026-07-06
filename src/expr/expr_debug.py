from pandas import DataFrame

from src.conf.expr_conf_tpl import ExperimentPlan
from src.pipeline.pipeline_bak import Pipeline
from src.scores.metrics import METRICS
from src.scores.score_calculator import ScoreCalculator
from src.store.dp_repo_new import Datapoint, DatapointRepositoryNew


def report_dps_scores(dps: list[Datapoint]):
    print("DPS for report:", len(dps))
    score_calculator = ScoreCalculator(METRICS)
    scores_df = score_calculator.calc(dps)

    scores = scores_df.mean().to_dict()
    na_scores = scores_df.isna().sum().to_dict()

    print("DPs Count:", len(dps))
    for metric, score in scores.items():
        print(f"{metric}: {score}, NAs:{na_scores[metric]}")
    return scores_df


def debug_expr_dps(dps: list[Datapoint], scores_df: DataFrame):
    pass
    for dp in dps:
        idx = dp.input.idx
        # print("-" * 100)
        # print("IDX:", idx)
        # print("Question:", dp.input.question)
        # print("Masked  :", dp.state.symbolic_question)
        # print("Schema  :", dp.state.symbolic_schema)
        # print("Instr  :", dp.state.sql_instructions)
    #     score = scores_df.loc[idx, 'SchemaLinkRecall']
    #     if score < 1:
    #         print("-" * 50)
    #         print("DP:", dp.input.idx)
    #         print("Question:", dp.input.question)
    #         print("Gold:", dp.input.gold_schema_links)
    #         print("Pred:", dp.state.schema_links)


def report_expr_dps(plan: ExperimentPlan, pipe: Pipeline):
    repo = DatapointRepositoryNew()
    for conf in plan.confs:
        last_stage = len(pipe.stages)
        dps = repo.list_expr_dps(conf.idx.serialize_to_string(), last_stage)
        scores_df = report_dps_scores(dps)
        debug_expr_dps(dps, scores_df)
        # pass
        # last_stage = len(self.pipe.stages)
        # dps = self.data_repo.list_expr_dps(conf.idx.serialize_to_string(), last_stage)
        # # dps = self.filter_dps(dps)
        # print("DPS for report:", len(dps))
        # states = list(map(lambda dp: dp.state.dict(), dps))
        # df = pd.DataFrame(states)
        # logger.info(f"Experiment: {conf.idx}")
        # logger.info(f"\tFound {len(dps)} datapoints")
        # logger.info(df.columns)
        # if "exec_acc" in df.columns:
        #     logger.info(f"\tExec acc: {df['exec_acc'].mean()}")
        #     logger.info(f"\tExec (non-NA): {df['exec_acc'].notna().sum()}")
        #
        # if "rea" in df.columns:
        #     logger.info(f"\tREA: {df['rea'].mean()}")
        #     logger.info(f"\tREA (non-NA): {df['rea'].notna().sum()}")
