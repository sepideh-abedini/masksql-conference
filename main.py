import asyncio

from src.pipeline.dummy_stages import Stage1, Stage2, Stage3
from src.pipeline.pipeline import Pipeline
from src.store.repository import RedisCRUD, Datapoint
from src.utils.log_utils import configure_logging
from src.utils.time_utils import Timer


async def main():
    configure_logging()
    crud = RedisCRUD()
    eid = "e1"
    did = "d1"
    dps = []
    for i in range(10):
        dp = Datapoint(eid=eid, did=f"d{i}", input=dict(), output=dict())
        dps.append(dp)

    p = Pipeline([
        Stage1(),
        Stage2(),
        Stage3()
    ])

    timer = Timer.start()
    tasks = []
    for dp in dps:
        tasks.append(p.run(dp))
    await asyncio.gather(*tasks)
    # print(r1)
    # print(r2)
    print(timer.lap())
    # print("Hello")


if __name__ == '__main__':
    asyncio.run(main())
