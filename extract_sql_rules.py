import asyncio

from src.store.dp_repo_new import DatapointRepositoryNew
from src.utils.llm_util import send_prompt

store = DatapointRepositoryNew()
mask_dps = store.list_expr_dps("tmp-expr-ds2-300-new", 20)

print(len(mask_dps))

instructions = [d.state.repaired_symbolic_sql_instructions for d in mask_dps]

PROMPT = f"""Extract a set of SQL construction rule templates from the following instructions.
Rules should be templates, they should include [T],[C], or [V] placeholders for table, column, and value respectively and
no concrete items.
{instructions}"""

result = asyncio.run(send_prompt(PROMPT, model="anthropic/claude-sonnet-5"))

print(result)
