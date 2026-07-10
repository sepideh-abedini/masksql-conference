import asyncio

from dotenv import load_dotenv

from src.db.sqlite_facade import SqliteFacade
from src.pipeline.pipes.experimental.add_filtered_schema import AddFilteredSchema
from src.pipeline.pipes.experimental.add_filtered_schema_slm import AddFilteredSchemaSlm
from src.pipeline.pipes.experimental.add_resd import AddResd
from src.pipeline.pipes.experimental.construct_sql import ConstructSql
from src.pipeline.pipes.experimental.construct_sql_extra import ConstructSqlExtra
from src.pipeline.pipes.experimental.copy_field import copy_from_state
from src.pipeline.pipes.experimental.fix_eq_literals import FixEqLiterals
from src.pipeline.pipes.experimental.fix_symb_instr import RepairSymbolicInstructions
from src.pipeline.pipes.experimental.gen_masked_instructions_extra import GenerateSymbolicInstructionsExtra
from src.pipeline.pipes.experimental.gen_masked_sql_with_local_explain import GenerateSymbolicSqlWithLocalExplain
from src.pipeline.pipes.experimental.rank_schema_resd import RankSchemaResd
from src.pipeline.pipes.experimental.slm_table_filter import SlmTableFilter
from src.pipeline.pipes.experimental.tmp_llm_gen import TmpLlmGen
from src.pipeline.pipes.new.unmask import UnmaskInstructions
from src.pipeline.pipes.new.unmask_tmp_llm_output import UnmaskTmpLlmOutput
from src.pipeline.pipes.workshop_steps.add_sym_question_workshop import AddSymbolicQuestionWorkshop
from src.store.dp_repo_new import DatapointRepositoryNew

load_dotenv()

from src.conf.expr_conf_tpl import ExperimentConfigTemplate


async def main():
    key = "tmp-expr-ds2-300-new:0:bird_800:20"

    repo = DatapointRepositoryNew()
    dp = repo.read_key(key)
    dbf = SqliteFacade("data/databases")
    print("--------------")
    print("extra tables:", dp.state.extra_join_tables)
    print("filtered extra tables:", dp.state.filtered_extra_join_tables)
    print("--------------")
    print(dp.state.schema_items)
    print("--------------")
    print(dp.state.unfiltered_db_schema)
    print("--------------")
    print("--------------")
    print(dp.state.filtered_db_schema)
    print("--------------")
    # print(dp.state.symbolic_sql_instructions)
    # print(dp.state.tmp_llm_output)
    # print("--------------")
    # print(dp.state.unmasked_tmp_llm_output)
    # print("--------------")
    # print(dp.state.db_schema)
    # print("--------------")
    # print(dp.state.sql_instructions)
    # print("--------------")
    # print("--------------")
    # print(dp.input.query)
    # print("--------------")
    # print("--------------")
    # print(dp.state.gold_res)
    # print("--------------")
    # print("--------------")
    # print(dp.state.pred_res)
    # print("--------------")
    # print(dp.state.pred_sql)
    # print(dbf.execute_with_timeout(dp.input.db_id, dp.state.pred_sql, 15))
    # print(dp.input.question)
    # print(dp.state.symbolic_question)
    # print(dp.state.schema_links)
    # print("---")
    # print(dp.state.symbolic_sql_instructions)
    # print(dp.state.sql_instructions)
    # print(dp.state.concrete_sql)
    # print(dp.state.local_sql)
    # step = RepairSymbolicInstructions(conf)
    # step = UnmaskInstructions(conf)
    # print(result.state.symbolic_sql_instructions)
    # print(result.state.repaired_symbolic_sql_instructions)
    # print(result.state.sql_instructions)
    # step = GenerateSymbolicSqlWithLocalExplain(conf)
    # step = RepairSymbolicInstructions(conf)
    # step = ConstructSqlNoQuestion(conf)
    # result = await step.process(dp)
    # print(result.state.local_sql)
    # print(dp.state.symbolic_question)
    # print(result.state.symbolic_sql_instructions)
    # print("---")
    # print(result.state.repaired_symbolic_sql_instructions)
    # print("---")
    # print(result.state.sql_instructions)
    # write_json("dp.dump.json", dp.model_dump())
    # prompt = f"""Fix any errors in the following instruction regarding inconsistencies with the schema:\nInstructions:{result.state.symbolic_sql_instructions}\nSchema:{dp.state.symbolic_schema}"""
    # res = await send_prompt(prompt, model="openai/gpt-4.1-mini")
    # print(res)
    # print(result.state.local_sql)
    # print(dp.state.db_schema)
    # print(result.state.concrete_sql)


if __name__ == '__main__':
    asyncio.run(main())
