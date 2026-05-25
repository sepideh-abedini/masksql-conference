from pydantic import BaseModel


class State(BaseModel):
    db_schema: str | None = None
    padded_db_schema: str | None = None
    schema_items: list[str] | None = None
    values: list[str] | None = None
    value_links: dict[str, str | list[str]] | None = None
    schema_links: dict[str, str | list[str]] | None = None
    explicit_links: dict[str, str] | None = None
    db_id_refs: list[str] | None = None
    actual_to_symbol: dict[str, str] | None = None
    symbol_to_actual: dict[str, str] | None = None
    symbolic_schema: str | None = None
    masked_terms: dict[str, str] | None = None
    symbolic_question: str | None = None
    masked: int | None = None
    symbol_to_value: dict[str, str] | None = None
    masked_to_links: dict[str, str | list[str]] | None = None
    symbolic_sql: str | None = None
    symbolic_sql_repaired: str | None = None
    concrete_sql: str | None = None
    pre_repair_acc: int | None = None
    pre_repair_err: str | None = None
    pre_repair_res: list[tuple] | None = None
    pred_sql: str | None = None
    exec_acc: int | None = None
    pred_err: str | None = None
    gold_res: list[tuple] | None = None
    pred_res: list[tuple] | None = None

    #     Experimental
    local_sql: str | None = None
    symbolic_local_sql: str | None = None
    symbolic_sql_instructions: str | None = None
    sql_instructions: str | None = None
    rea: int | None = None
    tc_original: list[str] | None = None
    final_sql: str | None = None

    slm_db_id: str | None = None
    scrambled_links: dict[str, str] | None = None
