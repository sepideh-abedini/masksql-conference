import asyncio
import os

from tqdm.asyncio import tqdm, tqdm_asyncio

ASYNC_BATCH = int(os.environ.get("ASYNC_BATCH", 1))


async def apply_async(fun, dps, desc=""):
    tasks = []
    semaphore = asyncio.Semaphore(10)

    async def run_limited(dp):
        async with semaphore:
            return await fun(dp)

    for dp in dps:
        tasks.append(run_limited(dp))

    results = await tqdm_asyncio.gather(
        *tasks,
        total=len(tasks),
        desc=desc,
    )
    return results
