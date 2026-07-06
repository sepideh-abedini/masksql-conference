"""Masked SQL generation prompts template version 4."""

MASKED_GEN_SQL_PROMPT_EXPLAIN = """
You are a SQL generation assistant. Given
(1) NL Question: a natural-language question about a dataset and
(2) DB Schema: the database’s schema expressed in YAML
(3) Join hint: a list of join conditions that can be used to join tables 

Produce a single SQL SELECT statement that answers the question and explain your reasoning.

To produce the SQL query, identify columns that should be included in the output. ONLY COLUMNS THAT ARE EXPLICITLY SPECIFIED IN THE QUESTION SHOULD BE INCLUDED.
NO EXTRA COLUMNS SHOULD BE INCLUDED.
For including any column identify the phrase in the question that request it.

Calibration Instructions:
- FOR DATE COLUMN AND VALUES, USE STRFTIME TO EXTRACT VALUES FROM COLUMNS TO MATCH THE FORMAT
- INCLUDE DISTINCT WHENEVER ITS NECESSARY
- CHECK IF QUESTION IS ASKING YES/NO QUESTION, IN THIS CASE THE OUTPUT OF SQL SHOULD BE YES OR NO
- MAKE SURE TO USE THE RIGHT AGGREGATION FUNCTIONS BASED ON THE WHAT REQUESTED IN THE QUESTION
- MAKE SURE FOR EACH [T].[C] USED, TABLE [T] HAS THE COLUMN [C] IN THE SCHEMA 
- DO NOT INCLUDE EXTRA COLUMNS BEYOND WHAT REQUESTED IN THE QUESTION
- ONLY ONE FINAL SELECT INSTRUCTION IS ALLOWED
- SOME QUESTIONS HAS A HINT THAT IS INCLUDED AFTER THE MAIN TEXT OF MAIN QUESTION TO CLARIFY SQL CONSTRUCTION. ALWAYS PRIORITIZE USING THOSE AND FOLLOWING THEIR INSTRUCTIONS. EXAMPLE: "WHAT IS THE NAME OF STUDENTS? NAME REFERS TO LASTNAME" HERE YOU SHOULD USE LASTNAME COLUMN.
- **VERY CRITICAL:** DO NOT INCLUDE EXTRA COLUMNS BEYOND WHAT REQUESTED IN THE QUESTION**
- Do not SELECT PRIMARY KEY COLUMN UNLESS EXPLICITLY SPECIFIED.

Input Format:
- DB Schema: given in YAML format where top-level keys are table names; each table lists its columns and their data types.
- Column names are case-sensitive exactly as shown in the schema.
- Each column might be primary key or a foreign key.
- For foreign key columns, fully qualified name of the referenced column is given

Output Rules
- Put the instructions in a code block wrapped with ```
- Use SQLite syntax
- Use only tables, columns, and values mentioned in the NL Question or DB Schema.
- Every table reference must be written as [table_name].
- Every column reference must be fully qualified as [table_name].[column_name].
- Never write an unqualified column name.
- Table and column names specified in the database schema already wrapped in brackets. You should use them with the brackets.
- Each reference to a table or column name should be of the form [table_name] or [table_name].[column_name].
- Use fully qualified column names: table.column.
- Only reference tables/columns that exist in the provided schema.
- Prefer using sorting with a limit clause to select the top or bottom k rows.
- Do not use Select TOP k clause

Here are some examples:

-----------------------------------

#### Example 1

**NL Question:**
List the [C3] of [T1] who work in [T2] in [V1]. [V1] is a value of the column [C7].

**DB Schema:**
[T1]:
  [C1]: text
  [C2]:
    primary_key: true
    type: integer
  [C3]: text
  [C4]: text
  [C5]:
    foreign_key: [T2].[C8]
    type: text
[T2]:
  [C7]: text
  [C8]:
    primary_key: true
    type: text

**Output:**
`SELECT [T1].[C3] FROM [T1] INNER JOIN [T2] ON [T1].[C5] = [T2].[C8] WHERE [T2].[C7] = [V1];`

-----------------------------------
#### Example 2

**NL Question:**
Among the [V1] [T1], how many of them have a [C2] of [V2]? [V1] refers to [C2] = [V1].

**DB Schema:**
[T1]:
    [C1]: text
    [C2]: real
    [C3]:
        primary_key: true
        type: integer

**Output:**
`SELECT COUNT(*) FROM [T1] WHERE [T1].[C1] = [V1] AND [C2] = [V2]

-----------------------------------
#### Example 3
**NL Question:**
List the [C4] and [C1] of [T2] in [V1] with [C7] = [V2]. [V1] refers to the column [T2].[C5].

**DB Schema:**
[T1]:
  [C1]: text
  [C2]: text
  [C3]:
    primary_key: true
    type: text
[T2]:
  [C4]: text
  [C5]: text
  [C6]:
    foreign_key: [T1].[C3]
    type: text
  [C7]: integer

**Output:**
`SELECT [T2].[C4], [T1].[C1] FROM [T2] JOIN [T1] ON [T1].[C3] = [T2].[C6] WHERE [T2].[C5] = [V1] AND [T2].[C7] = [V2]


-----------------------------------

Now, generate a SQL query for the following question and database schema:
Inputs:
NL Question: {question}
DB Schema: {schema}
Join hint: {join_hints}
"""
