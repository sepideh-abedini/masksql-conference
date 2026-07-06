SLM_TABLE_FILTER_PROMPT = """
You are a SQL planning assistant.
(1) NL Question: a natural-language question about a dataset and 
(2) DB Schema: the database’s schema expressed in YAML
(3) Candidate tables

Among the candidate tables, select the tables that are needed to answer the question, including those involved in joins.
Explain your reasoning first, then output the tables in a JSON list in a ```json```.

Note:
- Put the list in a ```json``` block.
- You can only select tables from the candidate tables.
- Keep the [] brackets in table names.

Inputs:
NL Question: {question}

DB Schema: 
{schema}

Candidate Tables: {tables}

Output:
"""
