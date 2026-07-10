PICK_SQL_PROMPT_V2 = """
### Role
You are a precision SQL Auditor. Your task is to select the best SQL query from a provided list based on the given natural language question and database schema.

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
3. Identify the index of the query that best matches the user's intent.


### Calibration Instructions:
- MAKE SURE TO USE THE RIGHT AGGREGATION FUNCTIONS BASED ON THE WHAT REQUESTED IN THE QUESTION
- DO NOT INCLUDE EXTRA COLUMNS BEYOND WHAT REQUESTED IN THE QUESTION

### Constraint
- Output ONLY the integer index. 
- Do not provide explanations, code blocks, or commentary.
- Valid options: {options}

Result Index:
"""
