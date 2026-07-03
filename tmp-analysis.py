from src.store.dp_repo_new import DatapointRepositoryNew

store = DatapointRepositoryNew()

mask_dps = store.list_expr_dps("tmp-expr-ds2-300-new", 20)
# direct_dps = store.list_expr_dps("direct-llm-ds2-100", 5)
direct_dps = store.list_expr_dps("direct-llm-ds2-300", 5)

print(len(mask_dps))
print(len(direct_dps))

direct_map = dict()
for dp in direct_dps:
    direct_map[dp.input.idx] = dp

for dp in mask_dps:
    dp2 = direct_map[dp.input.idx]
    if dp2.state.pred_err is not None:
        continue
    if dp.state.exec_acc == 0 and dp2.state.exec_acc == 1:
        pred_res = dp.state.pred_res if dp.state.pred_res is not None else []
        if set(pred_res) == set(dp.state.gold_res):
            continue
        print("-" * 100)
        print("IDX", dp.redis_key)
        print("DBID", dp.input.db_id)
        print("Que    :", dp.input.question)
        print("Masked :", dp.state.symbolic_question)
        print("-----")
        print("Schema links:", dp.state.schema_links)
        print("Value  links:", dp.state.value_links)
        print("-----")
        print('Gold Res:', dp.state.gold_res)
        print('Pred Res:', dp.state.pred_res)
        print("-----")
        print('Gold SQL:', dp.input.query)
        print('Pred SQL:', dp.state.pred_sql)
        print("-----")
        print("Instr Symb:", dp.state.symbolic_sql_instructions)
        print("Repair Symb:", dp.state.repaired_symbolic_sql_instructions)
        print("Instr Conc:", dp.state.sql_instructions)
        print("-----")
        print('Conc SQL:', dp.state.concrete_sql)
        print("-----")
        print('Pred Err:', dp.state.pred_err)
        print("-----")
        print(dp.state.db_schema)
        print(dp.state.symbolic_schema)
        # print('Mask:', dp.input.query)
        # print('Mask:', dp.state.pred_sql)
        # print('Mask:', dp2.input.query)
        # print('SLM :', dp2.state.pred_sql)
        # print('Mask res', dp.state.pred_res)
        # print('SLM err', dp2.state.pred_err)
        # print('SLM res', dp2.state.pred_res)
        print('_' * 20)
        # print(dp.state.symbolic_sql_instructions)
        # print()
        # print(dp.state.sql_instructions)
        # print()
#
