# New Pipeline

Each step in the pipeline reads a datapoint and adds one or more fields to it.

- 1: AddResd
- 2: RankSchemaResd
- 3: AddFilteredSchema
- 4: SlmTableFilter
- 5: AddFilteredSchemaSlm
- 6: CopyStep_filtered_db_schema_to_db_schema
- 7: CopyStep_gold_value_links_to_value_links
- 8: CopyStep_gold_schema_links_to_schema_links
- 9: AddSymbolTable
- 10: AddSymbolicSchemaWorkshop
- 11: AddSymbolicQuestionWorkshop
- 12: LlmJoinHint
- 13: GenerateSymbolicInstructionsExtra
- 14: UnmaskInstructions
- 15: ConstructSql
- 16: ConstructSqlNoQuestion
- 17: ExecuteConcreteSql
- 18: RepairSQL
- 19: FixInvalidColumnReferences
- 20: MatchLiteralsWithQuestion
- 21: FixEqLiterals
- 22: AddDistinct
- 23: PickSql

Examples are given for each step to only show how the output looks like.

Each step compares it to the workshop version.
Changed means the same step is used but some parts of the algorithm are changed.

## 1. AddResd (Same)

Reading the resd_output.json file and adding its output to each datapoint.
The output is a list of ranked schema items.
Example:

```json
[
    "authors.city",
    "authors.state",
    "authors.phone"
]
```

## 2. RankSchemaResd (Same)

Converts the field added by 1 to the format "COLUMN:[TABLE]:[COLUMN]" or "TABLE:[TABLE]"

```json
[
    "TABLE:[authors]",
    "COLUMN:[authors].[city]",
    "COLUMN:[authors].[state]",
    "COLUMN:[authors].[phone]",
    "COLUMN:[authors].[address]"
]
```

## 3. AddFilteredSchema (Changed)

Read the database schema of the datapoint and filters the tables and columns based on the field added by 2.

### Difference

- Tables that can join filtered tables are added.
- Format of the date column is added to the schema ('[birth]': date:YYYY-MM-DD)

```yaml
'[account]':
  '[account_id]':
    primary_key: true
    type: integer
  '[date]': date:YYYY-MM-DD
  '[district_id]':
    foreign_key: '[district].[district_id]'
    type: integer
```

## 4. SlmTableFilter (New)

Prompt SLM.

Input:

- Question
- Filtered schema (3)
- Extra added tables by 3

Output:

- A subset of extra tables that are relevant to the question.

Send the question and extra tables added by 3 to SLM and filter only the tables that are relevant to the question.

Example:

```json
[
    "[district]"
]
```

## 5. AddFilteredSchemaSlm (New)

Update the database schema based on the output of 4.

```yaml
'[account]':
  '[account_id]':
    primary_key: true
    type: integer
  '[date]': date:YYYY-MM-DD
  '[district_id]':
    foreign_key: '[district].[district_id]'
    type: integer
```

## SchemaLinks

Currently, we are using the gold schema links.

#### Value Links

```json
{
    "CA": "[authors].[state]",
    "Oakland": "[authors].[city]"
}
```

#### Schema Links

```json
 {
    "authors": "TABLE:[authors]",
    "city": "COLUMN:[authors].[city]",
    "staying": "COLUMN:[authors].[city]",
    "authors.city": "COLUMN:[authors].[city]"
}
```

## 9. AddSymbolTable (Same)

Add a map of schema items to their masked symbols.

Example:

```json
{
    "[account]": "[T1]",
    "[account].[account_id]": "[C1]",
    "[account].[date]": "[C2]",
    "[account].[district_id]": "[C3]",
    "[account].[frequency]": "[C4]"
}
```

## 10. AddSymbolicSchema (Same)

Add masked schema using the map added by 9.

Example:

```yaml
'[T1]':
  '[C1]':
    primary_key: true
    type: integer
  '[C2]': date:YYYY-MM-DD
  '[C3]':
    foreign_key: '[T5].[C17]'
    type: integer
```

## 11. AddSymbolicQuestion (Same)

Add masked question using the map added by 9.

Example:

```txt
How many [T2] [T1] their [C7] in [V1] [C15] were [C4]? [V1] is a value of the column [C15]; [V2] is a value of the column [C4]
```

## 12. LlmJoinHint (New)

Prompt LLM.

Input:

- Masked question
- Masked schema

Output:

- A list of join conditions: t1.c1 = t2.c2 that are relevant to the question.

```json
[
    "[T1].[C1] = [T2].[C6]"
]
```

## 13. GenerateSymbolicInstructions (New)

Prompt LLM.

Input:

- Masked question
- Masked schema
- Join conditions

Output:

- A list of instructions to generate the SQL query.

Example:

```text
1. Filter [T2].[C7] = [V1]
2. Filter [T2].[C4] = [V2]
3. Count rows from [T2]
```

## 14. UnmaskInstructions (New)

Unmask the instructions added by 13.

Example:

```text
1. Filter [characters].[character name] = Lethal Weapon 2
2. Filter [actor].[gender] = Male
3. Count rows from [characters]
```

## 15. ConstructSql (New)

Prompt SLM.

Input:

- Original question
- Original schema
- LLM instructions (from 14)

Output:

- concrete_sql

## 16. ConstructSqlNoQuestion (New)

Prompt SLM. Same as 15, but without the question.

Input:

- Original schema
- LLM instructions (from 14)

Output:

- local_sql

## 17. ExecuteConcreteSql (Same)

Execute the concrete SQL query. Extract execution result and error message, if query fails.

## 18. RepairSQL (Same)

Prompt SLM.

Input:

- Original question
- Original schema
- Concrete_sql
- Execution_result or error message of concrete_sql

Output:

- repair_sql

## 19. FixInvalidColumnReferences (Same)

Replace each invalid column reference in the repair_sql.
These are references in the query like "t1.c1" where "t1" doesn't have a column c1.
We then search the schema for the correct column of c1.
If c1 is unique, we can find the correct table and then we replace it in the query.
We limit the search to the tables that are used in the query, not all tables in the schema.

## 20. MatchLiteralsWithQuestion (Same)

For each literal in the query, if we found it in the question ignorecase, we replace it with
the exact literal (matching case) from the question.
We first look in the evidence and then in the question.
If we found a match in evidence, we ignore the question match.

## 21. FixEqLiterals (New)

For each literal in the query in a equality expression (=, ≠, IN),
then we find the corresponding column, then we extract all values from that column,
then we replace the literal with the most similar extracted value.
Similarity is determined by embedding using all-MiniLM-L6-v2 model.

## 22. AddDistinct (New)

Deterministically add a DISTINCT to the query.
We parse the ast and add distinct to the top level select statement.
Output: distinct_sql

## 23. PickSql (Changed)

Prompt SLM:
Input:

- original question
- original schema
- list of candidate queries
- list of execution result of each query
  Output:
- index of the best query

Candidate queries are [concrete_sql, local_sql, repair_sql, distinct_sql]
We filter out queries that fail to execute or return empty result.

### Difference

- Use exec result to filter out queries that fail to execute.


