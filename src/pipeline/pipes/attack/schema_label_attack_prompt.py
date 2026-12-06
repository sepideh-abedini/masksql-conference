SCHEMA_LABEL_ATTACK_PROMPT = """
Your goal is to guess the original table and column names of a masked database schema, using the masked question as context.

You are given:
(1) NL Question: a masked natural-language question referring to the schema
(2) DB Schema: the masked database schema in YAML, where table names and column names are replaced with sanitized strings
(3) Output Template: a dictionary where each key is a table or column symbol and the value is a list of {top_k} "?" placeholders to replace with your top {top_k} best guesses of its original name, ranked from most to least likely

Output Rules:
- Fill in each "?" with a guess of the original table or column name.
- Each list must contain exactly {top_k} distinct guesses, ordered from most to least likely.
- Output valid JSON ONLY.
- The output must be a dictionary where keys are the schema symbols and values are lists of {top_k} guessed names.
- Do not include any comments or extra text.

Here is an example:

-----------------------------------
Example (top_k=3):
NL Question: What is the [C001] of [T20] who have a [T21] with [C002] higher than 1000?
DB Schema:
    [T20]:
        [C001]: text
    [T21]:
        [C002]: number
Output Template:
{{
    "[T20]": ["?", "?", "?"],
    "[C001]": ["?", "?", "?"],
    "[T21]": ["?", "?", "?"],
    "[C002]": ["?", "?", "?"]
}}

OUTPUT:
{{
  "[T20]": ["people", "customer", "employee"],
  "[C001]": ["name", "full_name", "title"],
  "[T21]": ["car", "vehicle", "order"],
  "[C002]": ["horse_power", "price", "speed"]
}}

Now, guess the original table and column names for the following masked question and schema:
Inputs:
NL Question: {question}
DB Schema: {schema}
Output Template (top_k={top_k}):
{output_template}
"""
