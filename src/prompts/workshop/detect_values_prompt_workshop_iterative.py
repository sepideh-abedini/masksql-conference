"""Value detection prompts template version 3."""

DETECT_VALUES_PROMPT_WORKSHOP_ITERATIVE = """
You are given a natural language question.
The question is a textual representation of some SQL query a database for which we have the schema items.
Your goal is to find the first literal value, entities, constants, etc in the question.
Your output should be a single literal value found in the question.
You should exclude masked tokens: ###.
A list of schema items is given to exclude references to table or column names as these values. 
So, you should not detect those as these values.

Output Format:
- Output should be only a single string representing one of literal values in the question. 

Here are some Examples:

---------------------------------
Example 1:
Question: "What is the name of the instructor who located in London?"
Output:
"London"

---------------------------------
Example 2:
Question: "State the email of those who are staff of Murphy Diane whose number is 1002 and living in San Francisco staff of refers to reportsTO"
Output:
"Murphy Diane"

---------------------------------
Example 3:
Question: "State the email of those who are staff of [V1] whose number is 1002 and living in San Francisco staff of refers to reportsTO"
Output:
"1002"

---------------------------------
Example 4:
Question: "State the email of those who are staff of [V1] whose number is [V2] and living in San Francisco staff of refers to reportsTO"
Output:
"San Francisco"

Now generate the output list for the following question:
Question: {question}
"""
