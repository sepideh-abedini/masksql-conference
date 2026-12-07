from pydantic import BaseModel


class TokenUsage(BaseModel):
    input: float = 0
    output: float = 0
    model: str = ""
    remote: bool = False


class Latency(BaseModel):
    stage: str
    seconds: float


class SchemaAttackData(BaseModel):
    gold_choice: int
    attacker_choice: int
    candidate_db_ids: list[str] | None = None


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
    symbol_to_actual_list: dict[str, list[str]] | None = None
    symbolic_schema: str | None = None
    masked_terms: list[str] | None = None
    masked_terms_dict: dict[str, str] | None = None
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

    schema_attack: SchemaAttackData | None = None
    domain_attack: list[str] | None = None
    tra_topk_dict: dict[str, list[str]] | None = None
    schema_label_dict: dict[str, list[str]] | None = None
    token_trace: list[TokenUsage] = []
    latency_trace: list[Latency] = []

    #     Experimental
    conc_exec_acc: int | None = None
    conc_res: list[tuple] | None = None
    conc_err: str | None = None

    #     Experimental
    local_sql: str | None = None
    symbolic_local_sql: str | None = None
    symbolic_sql_instructions: str | None = None
    sql_instructions: str | None = None
    rea: int | None = None
    tc_original: list[str] | None = None
    final_sql: str | None = None
    analysis: str | None = None
    dup_fixed: str | None = None
    repaired_symbolic_sql_instructions: str | None = None
    tmp_llm_gen: str | None = None
    unmasked_tmp_llm_gen: str | None = None
    filtered_db_schema: str | None = None
    unfiltered_db_schema: str | None = None
    extra_join_tables: list[str] | None = None
    filtered_extra_join_tables: list[str] | None = None
    repair_sql: str | None = None
    distinct_sql: str | None = None
    symbolic_join_hint: str | None = None
    join_hint: str | None = None
    db_schema_value_samples: str | None = None
    schema_links_iter: list[str] | None = None
    orig_db_schema: str | None = None

    slm_db_id: str | None = None
    scrambled_links: dict[str, str] | None = None

    free_text: str | None = None
