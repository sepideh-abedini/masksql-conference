import asyncio

from dotenv import load_dotenv

from src.db.sqlite_facade import SqliteFacade
from src.store.tmp_repo import TempRepo

load_dotenv()

temp_repo = TempRepo()


async def main():
    all_dps = temp_repo.read_all()

    dbf = SqliteFacade("data/databases")

    print(len(all_dps))

    for dp in all_dps:
        if 'reason' in dp:
            continue
        db_id = dp["db_id"]
        gold_sql = dp["gold"]
        local_sql = dp["local"]
        conc_sql = dp["conc"]

        gold_res, gold_err = dbf.execute_with_timeout(db_id, gold_sql, 15)
        local_res, local_err = dbf.execute_with_timeout(db_id, local_sql, 15)
        conc_res, conc_err = dbf.execute_with_timeout(db_id, conc_sql, 15)

        print("-----------------------")


        print("schema:", dp["schema"])
        print()
        print(dp["idx"])
        print(dp["question"])
        print()
        print("local:", dp["local"])
        print()
        print("instr:", dp["instr"])
        print()
        print("conc:", dp["conc"])
        print()
        print("PRED:", dp["pred"])
        print()
        print("LLM:", dp["llm"])
        print()
        print("GOLD:", dp["gold"])
        print()
        print("Analysis:", dp["analysis"])

        print()

        if local_err is not None:
            print("Locl ERR:", local_err)
        else:
            print("Locl RES:", local_res[:10])

        if conc_err is not None:
            print("Conc ERR:", conc_err)
        else:
            print("Conc RES:", conc_res[:10])

        if dp["pred_err"] is not None:
            print("PRED ERR:", dp["pred_err"])
        else:
            print("PRED RES:", dp["pred_res"][:10])


        print("GOLD RES:", gold_res[:10])
        command = input("Next?")
        if command.strip() == "":
            continue
        dp['reason'] = command
        temp_repo.create(dp["idx"], dp)


if __name__ == "__main__":
    asyncio.run(main())
