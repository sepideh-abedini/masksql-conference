"""Schema linking prompts template version 4."""

SCHEMA_LINK_PROMPT_ITERATIVE = """
You are an assistant that links n-grams (sub-sequences of up to 3 consecutive words)
of a natural-language question to database schema items (tables or fully qualified columns).

You are given:
- Question: a natural language question.
- Schema Items: a list of schema items (table names or fully qualified column names).

Input Format:
- Each schema item is either "TABLE:[table]" or "COLUMN:[table].[column]".
- Not all listed schema items are relevant. Your goal is to identify the relevant ones.
- $$$ represent masked tokens that should be totally ignored.

Goal
Find the first most relevant n-gram (contiguous word sequences of length 1–3 taken from the question text)
to the single most relevant schema item.
Your output should be a pair of the form: "{{n-gram}}#{{schema item}}".

Mapping Rules:
- Consider all 1-, 2-, and 3-word spans.
- Prefer the most specific applicable term: column beats table when the question refers to an attribute.
- If no match if found, return empty string.
- Chose the shortest n-gram that maps to the schema item.
- If removing a word from an n-gram still points to the same schema item, use the shorter version.

Output Rules:
- Output only a pair of the form: "{{n-gram}}#{{schema item}}".
- Do not include any additional text, explanations, or formatting.

Here are some examples:

---------------------------------------------
Example 1:
Question:
“What is the name of the instructor who has the lowest salary and located in London?”
Schema items:
["TABLE:[instructor]", "COLUMN:[instructor].[name]", "COLUMN:[instructor].[salary]", "TABLE:[department]", "COLUMN[department].[name]"]

Output:
"name#COLUMN:[instructor].[name]"
    "salary": "COLUMN:[instructor].[salary]",
    "instructor": "TABLE:[instructor]"
    
---------------------------------------------
Example 2:
Question:
“What is the ### of the instructor who has the lowest salary and located in London?”
Schema items:
["TABLE:[instructor]", "COLUMN:[instructor].[name]", "COLUMN:[instructor].[salary]", "TABLE:[department]", "COLUMN[department].[name]"]

Output:
"instructor#TABLE:[instructor]"

---------------------------------------------
Example 3:
Question:
"What are the total payments of customers with no credit limit in 2003? total payment refers to SUM(amount)",
Schema Items: [
    "TABLE:[customers]",
    "COLUMN:[customers].[customernumber]",
    "COLUMN:[customers].[creditlimit]",
    "TABLE:[payments]",
    "COLUMN:[payments].[customernumber]",
    "COLUMN:[payments].[paymentdate]",
    "COLUMN:[payments].[amount]"
]

Output:
"payments#TABLE:[payments]"

Now generate the JSON object of mapping for the following question, schema items, and value list:
Question: {question}
Schema items: {schema_items}

Output:
"""
