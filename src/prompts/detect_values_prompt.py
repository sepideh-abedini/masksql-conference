DETECT_VALUES_PROMPT = """
You are given a natural language text and a list of schema items (table names or fully qualified column names).
Your goal is to find a list of literal values like entities, constants, etc in the natural language text.
Database schema is given to exclude table or column names as these values.

Output Format:
- Output should be a list of strings
- Each string should be quoted with double quotes. 

Here are some Examples:

---------------------------------
Example 1:
NL Text: "What is the name of the instructor who located in London?"
Schema Items:
- "TABLE:[instructor]"
- "COLUMN:[instructor].[id]"
- "COLUMN:[instructor].[name]"
- "COLUMN:[instructor].[age]"
- "COLUMN:[instructor].[location]"
Output:
["London"]

---------------------------------
Example 2:
NL Text: "State the email of those who are staff of Murphy Diane whose number is 1002 and living in San Francisco staff of refers to reportsTO"
Schema Items:
- "TABLE:[employee]"
- "COLUMN:[employee].[number]"
- "COLUMN:[employee].[email]"
- "COLUMN:[employee].[name]"
- "COLUMN:[employee].[reportsTo]"
- "COLUMN:[employee].[city]"
Schema Items:
Output:
["Murphy Diane", "1002", "San Francisco"]

---------------------------------
Example 3:
NL Text: Determine the email and Code of employee who are working at United State, state MA;
Schema Items:
- "TABLE:[employee]"
- "COLUMN:[employee].[code]"
- "COLUMN:[employee].[email]"
- "COLUMN:[employee].[country]"
- "COLUMN:[employee].[state]"
Output:
["United State", "MA"]

---------------------------------
Example 4:
NL Text: “Show me all reservations under the name David Johnson for hotel Hilton on 12/25/2023 with booking code 8793.”
Schema Items:
- "TABLE:[reservation]"
- "COLUMN:[reservation].[name]"
- "COLUMN:[reservation].[hotel]"
- "COLUMN:[reservation].[date]"
- "COLUMN:[reservation].[bookingCode]"
Output:
["David Johnson", "Hilton", "12/25/2023", "8793"]

Now generate the list of literal values for the following: 
NL Text: {question}
Schema Items: {schema_items}
"""
