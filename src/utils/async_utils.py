import asyncio
import os

from tqdm.asyncio import tqdm, tqdm_asyncio

ASYNC_BATCH = int(os.environ.get("ASYNC_BATCH", 1))


async def run_async(fun, vals, desc=""):
    tasks = []
    semaphore = asyncio.Semaphore(10)

    async def run_limited(args):
        async with semaphore:
            return await fun(*args)

    for val in vals:
        tasks.append(run_limited(val))

    results = await tqdm_asyncio.gather(
        *tasks,
        total=len(tasks),
        desc=desc,
    )
    return results
