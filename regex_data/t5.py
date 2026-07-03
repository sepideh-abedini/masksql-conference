from sqlglot import parse_one, exp


def is_top_level_aggregation(sql: str) -> bool:
    select = parse_one(sql).find(exp.Select)
    return any(
        isinstance(e, exp.AggFunc)
        for e in select.expressions
        for e in e.walk()
    )

sql = "SELECT Count(x), y FROM (SELECT count(*), y FROM table)"

print(is_top_level_aggregation(sql))
