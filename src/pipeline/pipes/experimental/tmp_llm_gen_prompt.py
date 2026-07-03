TMP_LLM_GEN_PROMPT = """
You are a SQL planning assistant.
(1) NL Question: a natural-language question about a dataset and 
(2) DB Schema: the database’s schema expressed in YAML
(3) Instructions: a step by step instructions for writing the correct SQL query

Which aggregate functions used in the instructions is not certain? Carefully inspect the column types to answer the question.

Inputs:
NL Question: {question}

DB Schema: {schema}

Instructions: {instructions}

Output:
"""
