from src.db.sqlite_facade import SqliteFacade
from src.pipeline.pipes.experimental.fix_literals import fix_literals_in_sql

dbf = SqliteFacade("data/databases")

from sqlglot import parse_one, exp


def main():
    dbid = "financial"
    question = "For the client who applied the biggest loan, what was his/her first amount of transaction after opened the account?"
    evidence = ""
    sql = "SELECT Count(client_id) FROM client AS T1 JOIN loan AS T2 ON T1.client_id = T2.account_id JOIN trans AS T3 ON T2.account_id = T3.account_id WHERE T2.amount = (SELECT MAX(amount) FROM loan) LIMIT 1"
    fixed_sql = fix_literals_in_sql(dbf, dbid, question, sql, evidence)
    print(sql)
    tree = parse_one(sql)
    top_select = tree.find(exp.Select)
    top_select.set("distinct", exp.Distinct())
    print(tree.sql())
    # print(fixed_sql)


if __name__ == '__main__':
    main()
