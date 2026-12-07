"""Value linking prompts template version 1."""

VALUE_LINKING_PROMPT_WORKSHOP = """
You are given:
	Question: A natural language question.
	Values List: A list of n-grams in the question that represent literal values, entities, constants, etc in the question.
    Column Names: A list of fully qualified column names of an underlying database.

Goal
Return a JSON object mapping from the Value List to the single most relevant column item.

Mapping Rules:
- The values of the map should be selected only from the given list of column names, no value should
be added or changed.

Output Rules:
- Output valid JSON only: double-quoted keys and values; no trailing commas.

Here are some Examples:

---------------------------------------------
Example 1:
Question: What is the name of the instructor who located in London?
Values List:
[ "London" ]
Column Names:
[
    "[instructor].[name]",
    "[instructor].[location]"
]

Output:
{{
    "London": "[instructor].[location]"
}}

---------------------------------------------
Example 2
Question:
"How many different orders with a total price greater than 4000 are cancelled? cancelled orders refer to status = 'Cancelled';",
Value List:
["4000", "Cancelled"]
Column Names: [
    "[orders].[ordernumber]",
    "[orders].[orderdate]",
    "[orders].[status]",
    "[orders].[sum_cost]",
    "[orders].[customernumber]"
]
Output:
{{
    "4000": "[orders].[sum_cost]",
    "Cancelled": "[orders].[status]"
}}
---------------------------------------------
Example 3:
Question:
"State the email of those who are staff of Murphy Diane whose number is 1002 and living in San Francisco staff of refers to reportsTO; San Francisco is a city;",
Value List:
[ "Murphy Diane", "1002", "San Francisco" ]
Column Names: [
    "[employees].[employeenumber]",
    "[employees].[firstname]",
    "[employees].[lastname]",
    "[employees].[email]",
    "[employees].[reportsto]",
    "[employees].[officecode]",
    "[offices].[officecode]",
    "[offices].[city]"
]
Output:
{{
    "Murphy Diane": "[employees].[reportsto]",
    "1002": "[employees].[employeenumber]",
    "San Francisco": "[offices].[city]"
}}

Now generate the mapping for the following Values List and Column Names based on the given question.
Question: {question}
Values List: {values}
Column Names: {columns}
"""
