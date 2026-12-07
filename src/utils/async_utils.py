import asyncio

from tqdm.asyncio import tqdm_asyncio

from src.env import env


async def run_async_single_arg(fun, vals, desc: str | None = None):
    tasks = []
    semaphore = asyncio.Semaphore(env.max_conc)

    async def run_limited(val):
        async with semaphore:
            return await fun(val)

    for val in vals:
        tasks.append(run_limited(val))
    if desc is None:
        results = await asyncio.gather(*tasks)
    else:
        results = await tqdm_asyncio.gather(
            *tasks,
            total=len(tasks),
            desc=desc,
        )
    return results


async def run_async(fun, vals, desc=""):
    tasks = []
    semaphore = asyncio.Semaphore(env.max_conc)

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
