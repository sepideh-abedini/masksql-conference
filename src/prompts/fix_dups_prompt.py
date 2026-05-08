FIX_DUPS_PROMPT = """
You are an SQL database expert tasked with correcting a SQL query. 
Your main goal is to inspect the question, SQL query and its execution result and
determine whether the query needs DISTINCT keyword, because duplicate rows exists in the result.
You should only change the query if its incorrect, otherwise return the same query.
You are also given a boolean that indicates whether results include duplicate rows.

**Output Format:** 
Present your corrected query as a single line of SQL code. 
Ensure there are no line breaks within the query.
Do not include any explanations, comments, or extra text.

Here are some examples: 

-------------------------------
Example 1:

Question:
List the names of all departments that have at least one employee.
  
The SQL query executed was:
SELECT T2.Dept_Name FROM Management AS T1 JOIN Department AS T2 ON T1.Department_ID = T2.Department_ID

The execution result: 
[["Engineering"], ["Engineering"], ["Sales"], ["Marketing"], ["Sales"]]

Duplicate rows:
True

Output:
SELECT DISTINCT T2.Dept_Name FROM Management AS T1 JOIN Department AS T2 ON T1.Department_ID = T2.Department_ID

======= Your task ======= 
************************** 
Question: {question} 
The SQL query: {sql} 
The execution result: {exec_res} 
Duplicate rows: {dup_results}
************************** 
Based on the question, analyze the result try to fix the query if needed. 
"""
