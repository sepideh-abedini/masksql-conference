MASKED_GEN_SQL_EXPLAIN_PROMPT_EXTRA = """
You are a SQL planning assistant.
(1) NL Question: a natural-language question 
(2) DB Schema: the database’s schema expressed in YAML
(3) Join hint: a list of join conditions that can be used to join tables 

Produce a numbered, completely clear, step-by-step list of instructions for writing the correct SQL query.
Explain your reasoning in a separate section.
Instructions should be completely clear without any ambiguity. Instructions should include all the necessary details needed.
Identify columns that should be included in the output. ONLY COLUMNS THAT ARE EXPLICITLY SPECIFIED IN THE QUESTION SHOULD BE INCLUDED.
NO EXTRA COLUMNS SHOULD BE INCLUDED.
For including any column identify the phrase in the question that request it.
IF NO COLUMN IS EXPLICITLY MENTIONED AS THE FINAL COLUMNS OF OUTPUT, DO NOT ARBITRARY PICK A COLUMN. e.g., FIND ALL [T].
 In this case ADD AN INSTRUCTION LIKE: "SELECT A SINGLE MOST NATURAL COLUMN THAT REPRESENTS THE TABLE, AVOID ID UNLESS EXPLICITLY SPECIFIED"
 Do not SELECT PRIMARY KEY COLUMN UNLESS EXPLICITLY SPECIFIED.

Input Format:
- All input data is masked. Table names are represented with [Ti], column names with [Ci], and literal values with [Vi].
- DB Schema: given in YAML format where top-level keys are table names; each table lists its columns and their data types.
- Column names are case-sensitive exactly as shown in the schema.
- Each column might be primary key or a foreign key.
- For foreign key columns, fully qualified name of the referenced column is given

Calibration Instructions:
- FOR DATE COLUMN AND VALUES, USE STRFTIME TO EXTRACT VALUES FROM COLUMNS TO MATCH THE FORMAT
- MAKE SURE TO INCLUDE INSTRUCTION FOR DISTINCT WHENEVER ITS NECESSARY
- DO NOT USE AMBIGUOUS REFERENCES IN THE INSTRUCTIONS SUCH AS: "FILTERED ROWS, EXTRACTED ROWS, REMAINING COLUMNS". YOU SHOULD EXPLICITLY MENTION WHAT YOU MEAN.
- CHECK IF QUESTION IS ASKING YES/NO QUESTION, IN THIS CASE THE OUTPUT OF SQL SHOULD BE YES OR NO
- MAKE SURE TO USE THE RIGHT AGGREGATION FUNCTIONS BASED ON THE WHAT REQUESTED IN THE QUESTION
- MAKE SURE FOR EACH [T].[C] USED IN THE INSTRUCTION, TABLE [T] HAS THE COLUMN [C] IN THE SCHEMA 
- THE FINAL INSTRUCTION SHOULD SPECIFY THE EXACT COLUMNS in EXACT ORDER THAT SHOULD BE INCLUDED IN THE OUTPUT: "SELECT C2,C3,C1"
- DO NOT INCLUDE EXTRA COLUMNS BEYOND WHAT REQUESTED IN THE QUESTION
- ONLY ONE FINAL SELECT INSTRUCTION IS ALLOWED
- SOME QUESTIONS HAS A HINT THAT IS INCLUDED AFTER THE MAIN TEXT OF MAIN QUESTION TO CLARIFY SQL CONSTRUCTION. ALWAYS PRIORITIZE USING THOSE AND FOLLOWING THEIR INSTRUCTIONS. EXAMPLE: "WHAT IS THE NAME OF STUDENTS? NAME REFERS TO LASTNAME" HERE YOU SHOULD USE LASTNAME COLUMN.
- **VERY CRITICAL:** DO NOT INCLUDE EXTRA COLUMNS BEYOND WHAT REQUESTED IN THE QUESTION**

Output Rules
- Put the instructions in a code block wrapped with ```
- Use SQLite syntax
- Use concise imperative wording.
- Each step must be on its own line.
- Use only tables, columns, and values mentioned in the NL Question or DB Schema.
- Number the steps starting from 1.
- Every table reference must be written as [table_name].
- Every column reference must be fully qualified as [table_name].[column_name].
- Never write an unqualified column name.
- Do NOT output SQL.
- Do NOT include explanations, commentary, markdown, or code fences.
- Each instruction must be a concrete SQL-construction step.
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

**Output**
1. Join [T1] and [T2] on [T1].[C5] = [T2].[C8]
2. Filter [T2].[C7] = [V1]
3. Select [T1].[C3]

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
1. Filter [T1].[C2] = [V1]
2. Filter [T1].[C2] = [V2]
3. Count rows from [T1]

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
1. Join [T2] and [T1] on [T2].[C6] = [T1].[C3]
2. Filter rows where [T2].[C5] = [V1]
3. Filter rows where [T2].[C7] = [V2]
4. Select [T2].[C4], [T1].[C1]

-----------------------------------

Now generate the numbered SQL-construction instructions for the following input.
Inputs:

NL Question: {question}

DB Schema: {schema}

Join Hint: {join_hint}

Output:
Reasoning:
Steps:
"""
