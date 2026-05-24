from src.store.dp_repo import DatapointRepository

store = DatapointRepository()

mask_dps = store.list_expr_dps("mask-new")
direct_dps = store.list_expr_dps("direct-slm")

print(len(mask_dps))
print(len(direct_dps))

direct_map = dict()
for dp in direct_dps:
    direct_map[dp.input.idx] = dp

for dp in mask_dps:
    dp2 = direct_map[dp.input.idx]
    if dp2.state.pred_err is not None:
        continue
    if dp.state.exec_acc == 1 and dp2.state.exec_acc == 0:
        print("-" * 100)
        print("IDX", dp.input.idx)
        print("DBID", dp.input.db_id)
        print("Que :", dp.input.question)
        print('Mask:', dp.input.query)
        print('Mask:', dp.state.pred_sql)
        print('Mask:', dp2.input.query)
        print('SLM :', dp2.state.pred_sql)
        print('Mask res', dp.state.pred_res)
        print('SLM err', dp2.state.pred_err)
        print('SLM res', dp2.state.pred_res)
        print('_' * 20)
        print(dp.state.symbolic_sql_instructions)
        print()
        print(dp.state.sql_instructions)
        print()
