import asyncio

from dotenv import load_dotenv

load_dotenv()

from src.pipeline.pipe_factory import PipelineFactory

from src.conf.expr_conf_tpl import ExperimentConfigTemplate
from src.store.dp_repo import DatapointRepository


async def main():
    conf_tpl = ExperimentConfigTemplate.load("configs/mask-new.yaml")
    conf = conf_tpl.instances()[0]
    pipe_factory = PipelineFactory()
    p = pipe_factory.get_pipeline(conf)
    p.validate()
    idx = "mask-new:0:bird_1107"
    repo = DatapointRepository()
    dp = repo.read(idx)
    dp = dp.copy(update={"eid": f"single-run", "stage": 0})
    res = await p.run(dp)
    print(res.idx)
    print(res.state.local_sql)
    print(res.state.pred_sql)
    print(res.state.pred_err)
    print(res.state.pred_res)
    print(res.state.exec_acc)


if __name__ == '__main__':
    asyncio.run(main())
