import asyncio

from dotenv import load_dotenv

from src.store.tmp_repo import TempRepo
from src.utils.json_utils import write_json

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

# direct_dps = store.list_expr_dps("direct-llm")
# mask_dps = store.list_expr_dps("mask-new")

direct_dps = store.list_expr_dps("mask-new-orig")
mask_dps = store.list_expr_dps("mask-new-tmp-hash-orig")

print("mask", len(mask_dps))
print("direct", len(direct_dps))

direct_map = dict()
for dp in direct_dps:
    direct_map[dp.input.idx] = dp

temp_repo = TempRepo()


async def main():
    bads = 0
    bad_ids = set()

    total = len(mask_dps)
    print("Masked: ", sum(map(lambda x: x.state.exec_acc, mask_dps)) / total)
    print("Direct: ", sum(map(lambda x: x.state.exec_acc, direct_dps)) / total)


    for dp in mask_dps:
        dp2 = direct_map[dp.input.idx]
        if dp.state.exec_acc == 0 and dp2.state.exec_acc == 1:
            # if dp.state.pred_err is None:
            #     continue
            stored_data = temp_repo.read(dp.input.idx)
            bad_ids.add(dp.input.idx)
            if stored_data is not None and "analysis" in stored_data:
                continue
            bads += 1
            print("-" * 100)
            print("IDX", dp.input.idx)
            print(dp.input.db_id)
            print("Question:", dp.input.question)
            print('Loca:', dp.state.local_sql)
            print("Symb:", dp.state.symbolic_local_sql)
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
            # res = await send_prompt(prompt, model="anthropic/claude-sonnet-4.6")
            res = "UNKNOWN"
            print("ERR: ", dp.state.pred_err)
            print("analysis:", res)
            new_data = {
                "idx": dp.input.idx,
                "question": dp.input.question,
                "db_id": dp.input.db_id,
                "schema": dp.state.db_schema,
                "gold": dp.input.query,
                "local": dp.state.local_sql,
                "instr": dp.state.sql_instructions,
                "conc": dp.state.concrete_sql,
                "pred_res": dp.state.pred_res,
                "pred_err": dp.state.pred_err,
                "pred": dp.state.pred_sql,
                "llm": dp2.state.pred_sql,
                "analysis": res
            }
            temp_repo.create(dp.input.idx, new_data)
            # print("REASON: ")
            # input("Next?")
    print(len(bad_ids))
    write_json("bad_ids.json", list(bad_ids))


if __name__ == '__main__':
    asyncio.run(main())
