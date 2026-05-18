PICK_SQL_PROMPT_V2 = """
### Role
You are a precision SQL Auditor. Your task is to select the most accurate SQL query from a provided list based on a natural language question and a database schema.

### Context
Question: {question}

Database Schema:
{schema}

### Candidate Queries
{queries}

### Execution Results of Candidate Queries [Truncated at 25 rows]
{results}

### Task
1. Analyze the Question and Schema to determine the required logic (joins, filters, aggregations).
2. Compare the Candidate Queries and their executions results against this logic.
3. Identify the index of the query that matches the user's intent exactly.

### Constraint
- Output ONLY the integer index. 
- Do not provide explanations, code blocks, or commentary.
- Valid options: {options}

Result Index:
"""
