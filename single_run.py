import asyncio

from dotenv import load_dotenv
from tqdm.asyncio import tqdm_asyncio

from src.pipeline.pipeline import Pipeline
from src.store.dp_idx import DatapointIdx
from src.store.dp_repo_new import DatapointRepositoryNew, Datapoint
from src.utils.json_utils import read_json
from src.utils.log_utils import configure_logging

configure_logging()

load_dotenv()

from src.pipeline.pipe_factory import PipelineFactory

from src.conf.expr_conf_tpl import ExperimentConfigTemplate
from src.store.dp_repo import DatapointRepository

all_bad_ids = [
    "bird_1141",
    "bird_1154",
    "bird_1177",
    "bird_832",
    "bird_1218",
    "bird_1057",
    "bird_1158",
    "bird_1069",
    "bird_1163",
    "bird_1085",
    "bird_816",
    "bird_1188",
    "bird_1286",
    "bird_800",
    "bird_109",
    "bird_170",
    "bird_1261",
    "bird_141",
    "bird_717",
    "bird_1060",
    "bird_773",
    "bird_189",
    "bird_808",
    "bird_795",
    "bird_1136",
    "bird_100",
    "bird_126",
    "bird_1027",
    "bird_1121",
    "bird_829",
    "bird_1119",
    "bird_1235",
    "bird_156",
    "bird_760",
    "bird_1098",
    "bird_190",
    "bird_751",
    "bird_99",
    "bird_128",
    "bird_779",
    "bird_1303",
    "bird_1304",
    "bird_96",
    "bird_1155",
    "bird_1306",
    "bird_113",
    "bird_749",
    "bird_749",
]

bad_ids = [
    "bird_96",
    "bird_100",
    "bird_128",
    "bird_156",
    "bird_170",
    "bird_189",
    "bird_190",
    "bird_749",
    "bird_773",
    "bird_779",
    "bird_800",
    "bird_1057",
    "bird_1069",
    "bird_1085",
    "bird_1119",
    "bird_1121",
    "bird_1136",
    "bird_1141",
    # "bird_1153",
    "bird_1155",
    "bird_1158",
    "bird_1177",
    "bird_1188",
    "bird_1218",
    "bird_1235",
    "bird_1261",
    "bird_1304",
]

bad_ids = [
    # "bird_779"
    # "bird_1119",
    # "bird_96"
    # "bird_1155"
    # "bird_1085"
    # "bird_1253"
    # "bird_153"
    # "bird_1121"
    # "bird_156"
    # "bird_749"
    # "bird_800"
    # "bird_1188"
    # "bird_1235"
    # "bird_1304"
    # "bird_773"
    # "bird_1261"
    # "bird_1141"
    # "bird_100"
    # "bird_128"
    # "bird_189"
    # "bird_1057"
    # "bird_1136"
    # "bird_1177"
    "bird_1218"
]


def read_data(dp_repo: DatapointRepositoryNew, questions_path: str, template_idx: str, index: int) -> list[Datapoint]:
    data = read_json(questions_path)
    dps = []
    for i, d in enumerate(data):
        dp = Datapoint(
            idx=DatapointIdx(template_idx=template_idx, index=index, input_idx=d['idx']), order=i,
            input=d, state=dict())
        dps.append(dp)
        dp_repo.create(dp)
    # logger.info(f"Datapoints initialized for {conf_idx}: {len(data)}")
    return dps


async def run_single(idx: str, tpl_idx: str, conf_file: str, questions_file: str):
    repo = DatapointRepositoryNew()
    conf_tpl = ExperimentConfigTemplate.load(conf_file)
    conf = conf_tpl.instances(repo)[0]
    pipe_factory = PipelineFactory()
    p = pipe_factory.get_pipeline(conf)
    p.validate()
    dps = read_data(repo, questions_file, tpl_idx, 0)
    key = f"{dps[0].idx.template_idx}:{dps[0].idx.index}:{idx}:0"
    dp = repo.read_key(key)
    if dp is None:
        raise Exception(f"Datapoint not found: {key}")
    print(dp.input.idx)
    print(dp.input.question)
    dp = dp.model_copy(update={"eid": f"single-run", "stage": 0})
    res = await p.run(dp)
    print("#" * 100)
    print("Symb Schema: ", res.state.symbolic_schema)
    print("Unfiltered Tables: ", res.state.extra_join_tables)
    print("Filtered Tables: ", res.state.filtered_extra_join_tables)
    print("Schema: ", res.state.db_schema)
    print("Filtered Schema: ", res.state.filtered_db_schema)
    print("---")
    print("Schema links", res.state.schema_links)
    print("Value links", res.state.value_links)
    print("Join: ", res.state.join_hint)
    print("Inst Symb:\n", res.state.symbolic_sql_instructions)
    print("Inst:\n", res.state.sql_instructions)
    print("*" * 10)
    print("SQL CONC: ", res.state.concrete_sql)
    print("SQL LOCL: ", res.state.local_sql)
    print("SQL REPR: ", res.state.repair_sql)
    print("SQL DIST: ", res.state.distinct_sql)
    print("*" * 10)
    print("SQL PICK: ", res.state.pred_sql)
    print("Gold: ", res.input.query)
    print("Pred RES: ", res.state.pred_res)
    print("Pred Err: ", res.state.pred_err)
    print("Gold RES: ", res.state.gold_res)
    print("SQues:", res.state.symbolic_question)
    print("Quest:", res.input.question)
    print(res.idx)
    print(res.input.db_id)
    print(f"EA [{res.idx.input_idx}]:", res.state.exec_acc)
    print(f"CEA [{res.idx.input_idx}]:", res.state.conc_exec_acc)


async def run_ids(ids: list[str], tpl_idx: str, conf_file: str, questions_file: str):
    tasks = []
    semaphore = asyncio.Semaphore(10)

    async def run_limited(idx):
        async with semaphore:
            return await run_single(idx, tpl_idx, conf_file, questions_file)

    for idx in ids:
        # tasks.append(run_single(idx, tpl_idx, conf_file, questions_file))
        tasks.append(run_limited(idx))

    results = await tqdm_asyncio.gather(
        *tasks,
        total=len(tasks),
        desc="Processing",
    )
    # await asyncio.gather(*tasks)


async def main():
    conf_file = "configs/tmp-expr.yaml"
    questions_file = "data/bird_300_alt_v2/questions.json"
    tpl_idx = "tmp-expr-ds2-300-new"

    # await run_single("bird_717", tpl_idx, conf_file, questions_file)
    await run_ids(bad_ids, tpl_idx, conf_file, questions_file)

    # idx = "mask-new:0:bird_717"
    # idx = "bird_717"
    # key = f"{dps[0].idx.template_idx}:{dps[0].idx.index}:{idx}:0"
    # dp = repo.read_key(key)
    # print(dp.input.idx)
    # print(dp.input.question)
    # dp = dp.model_copy(update={"eid": f"single-run", "stage": 0})
    # res = await p.run(dp)
    # print(res.idx)
    # print(res.state.schema_items)
    # print(res.state.local_sql)
    # print(res.state.concrete_sql)
    # print(res.state.pred_sql)
    # print(res.state.pred_err)
    # print(res.state.pred_res)
    # print(res.state.exec_acc)


#

if __name__ == '__main__':
    asyncio.run(main())
