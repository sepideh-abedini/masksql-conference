LOCAL_SQL_GEN_PROMPT = """
You are a SQL generation assistant.

Given:
(1) NL Question: a natural-language question about a database
(2) DB Schema: the database schema expressed in YAML
(3) Schema Links: a JSON object mapping question terms to database tables or columns
(4) Value Links: a JSON object mapping question values to database columns

Produce the SQL query that answers the question.

Calibration Instructions:
- MAKE SURE TO INCLUDE INSTRUCTION FOR DISTINCT WHENEVER ITS NECESSARY
- MAKE SURE TO USE THE RIGHT AGGREGATION FUNCTIONS BASED ON THE WHAT REQUESTED IN THE QUESTION
- YOU CAN USE "STRFTIME('%Y ...)" TO EXTRACT YEAR FROM A COLUMN

Input Format:
- DB Schema is given in YAML format.
- Top-level YAML keys are table names.
- Each table lists its columns and their data types.
- Column names are case-sensitive exactly as shown in the schema.
- Columns may be primary keys or foreign keys.
- For foreign key columns, the fully qualified referenced column is given.
- Schema Links identify which schema items correspond to terms in the question.
- Value Links identify which database columns contain values mentioned in the question.

Output Rules:
- Output ONLY the SQL query.
- Do NOT include explanations, markdown, comments, or code fences.
- Use only tables and columns that exist in the provided schema.
- Preserve table and column names exactly as shown in the schema, including brackets.
- Preserve linked values exactly as shown in the input unless normal SQL quoting is required.
- The query must be a single SELECT statement ending with a semicolon.

Examples:

-----------------------------------

#### Example 1

NL Question:
List the names of employees who work in departments located in Seattle.

DB Schema:
[employees]:
  [employee_id]:
    primary_key: true
    type: integer
  [name]: text
  [job_title]: text
  [department_id]:
    foreign_key: [departments].[department_id]
    type: integer
[departments]:
  [department_id]:
    primary_key: true
    type: integer
  [department_name]: text
  [city]: text

Schema Links:
{{
  "employees": "TABLE:[employees]",
  "names": "COLUMN:[employees].[name]",
  "departments": "TABLE:[departments]",
  "located in": "COLUMN:[departments].[city]"
}}

Value Links:
{{
  "Seattle": "[departments].[city]"
}}

Output:
SELECT [employees].[name] FROM [employees] JOIN [departments] ON [employees].[department_id] = [departments].[department_id] WHERE [departments].[city] = 'Seattle';

-----------------------------------

#### Example 2

NL Question:
Among employees in Sales, how many have a salary of 75000?

DB Schema:
[employees]:
  [employee_id]:
    primary_key: true
    type: integer
  [department]: text
  [salary]: real

Schema Links:
{{
  "employees": "TABLE:[employees]",
  "Sales": "COLUMN:[employees].[department]",
  "salary": "COLUMN:[employees].[salary]"
}}

Value Links:
{{
  "Sales": "[employees].[department]",
  "75000": "[employees].[salary]"
}}

Output:
SELECT COUNT(*) FROM [employees] WHERE [employees].[department] = 'Sales' AND [employees].[salary] = 75000;

-----------------------------------

#### Example 3

NL Question:
List the order dates and customer names for orders shipped to Canada with quantity 3.

DB Schema:
[customers]:
  [customer_id]:
    primary_key: true
    type: integer
  [customer_name]: text
  [email]: text
[orders]:
  [order_id]:
    primary_key: true
    type: integer
  [order_date]: text
  [ship_country]: text
  [customer_id]:
    foreign_key: [customers].[customer_id]
    type: integer
  [quantity]: integer

Schema Links:
{{
  "orders": "TABLE:[orders]",
  "order dates": "COLUMN:[orders].[order_date]",
  "customer names": "COLUMN:[customers].[customer_name]",
  "shipped to": "COLUMN:[orders].[ship_country]",
  "quantity": "COLUMN:[orders].[quantity]"
}}

Value Links:
{{
  "Canada": "[orders].[ship_country]",
  "3": "[orders].[quantity]"
}}

Output:
SELECT [orders].[order_date], [customers].[customer_name] FROM [orders] JOIN [customers] ON [orders].[customer_id] = [customers].[customer_id] WHERE [orders].[ship_country] = 'Canada' AND [orders].[quantity] = 3;

-----------------------------------

Now generate the SQL query for the following input.

NL Question:
{question}

DB Schema:
{schema}

Schema Links:
{schema_links}

Value Links:
{value_links}

Output:
"""
