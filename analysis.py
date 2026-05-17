import asyncio

from dotenv import load_dotenv

load_dotenv()

from src.store.dp_repo import DatapointRepository
from src.utils.llm_util import send_prompt

PROMPT = """
You are given a correct and incorrect query.
In one sentence, explain why incorrect query is not correct for the question.

Question: {question}
Incorrect Query: {mask}
Correct Query: {llm}
Incorrect Query Result: {mask_res}
Correct Query Result: {llm_res}
"""

store = DatapointRepository()

direct_dps = store.list_expr_dps("direct-llm")

mask_dps = store.list_expr_dps("mask-new")

print("mask", len(mask_dps))
print("direct", len(direct_dps))

direct_map = dict()
for dp in direct_dps:
    direct_map[dp.input.idx] = dp


async def main():
    bads = 0
    for dp in mask_dps:
        dp2 = direct_map[dp.input.idx]
        if dp.state.rea == 0 and dp2.state.rea == 1:
            bads += 1
            print("-" * 100)
            print("IDX", dp.input.idx)
            print(dp.input.db_id)
            print("Question:", dp.input.question)
            print('Loca:', dp.state.local_sql)
            print('Conc:', dp.state.concrete_sql)
            print('Mask:', dp.state.pred_sql)
            print('LLM :', dp2.state.pred_sql)
            print('Gold:', dp.input.query)
            # print('Inst [B]:', dp.state.sql_instructions)
            print("")
            print('Mask:', dp.state.pred_res)
            print('LLM :', dp2.state.pred_res)
            prompt = PROMPT.format(question=dp.input.question, mask=dp.state.pred_sql, llm=dp2.state.pred_sql,
                                   mask_res=dp.state.pred_res, llm_res=dp2.state.pred_res)
            res = await send_prompt(prompt, model="openai/gpt-5.5")
            print("analysis:", res)
            print("REASON: ")
            # print(res)
            # input("Next?")
    print(bads)


if __name__ == '__main__':
    asyncio.run(main())
