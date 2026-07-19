# MaskSQL

This repository contains MaskSQL pipeline for privacy-preserving Text-to-SQL.
The DS1 and DS2 datasets included in the `data/bs` directory.

Follow the instructions in the [Getting Started](#getting-started) section to run the pipeline.

To learn more about each pipeline stage used in MaskSQL, see the [Pipeline Stages](#pipeline-stages) section.

## Getting Started

### System Requirements

- Python 3.12
- Docker
- `unzip`

### Running MaskSQL pipeline on the DS2 dataset

1. Setup Redis

```
docker run -d --name redis -p 6379:6379 redis:latest
```

2. Setup python environment

```shell
uv sync
```

3. Download databases archive and extract it:

```yaml
mkdir -p local
wget ...
unzip databases -d local
```

4. Setup the environment variables:

```shell
cp .env.example .env
# Edit the .env file
```

5. Run the experiment

```shell
source .venv/bin/activate
python3 main-batch.py -c configs/conf.yaml
```

> Since the schema linking step requires a fine-tuned model,
> the [`post_schema_linking`](src/pipeline/pipes/post_schema_linking.py) pipeline
> skips pre-schema linking stages and reads the schema linking results saved previously.

## Pipeline Stages

Each pipeline is defined in a Python file inside the [`src/pipeline/pipes`](src/pipeline/pipes) directory.
Here, we describe the main pipeline stages of MaskSQL

## Filter Schema (SLM-RESDSQL)

Use RESDSQL with a fine-tuned model to extract a list of relevant schema items to the question.

Output Example:

```json
 [
    "book.book_id",
    "book.title",
    "book.language_id",
    "book.publisher_id",
    "book.isbn13",
    "book.*",
    "book_author.book_id",
    "book_author.author_id",
    "book_author.*",
    "author.author_name",
    "author.author_id",
    "author.*"
]
```

## RankSchemaResd

Convert the RESDSQL output from previous stage to a MaskSQL compatible format.

RESDSQL Format:

- Tables: `table_name`
- Columns: `table_name.column_name`

MaskSQL Format:

- Tables: `TABLE:[table_name]`
- Columns: `COLUMN:[table_name].[column_name]`

Outputs:

- Schema Items

Output Example:

```json
[
    "TABLE:[book]",
    "COLUMN:[book].[book_id]",
    "COLUMN:[book].[title]",
    "COLUMN:[book].[language_id]",
    "COLUMN:[book].[publisher_id]",
    "COLUMN:[book].[isbn13]",
    "COLUMN:[book].[*]",
    "TABLE:[author]",
    "COLUMN:[author].[author_name]",
    "COLUMN:[author].[author_id]",
    "COLUMN:[author].[*]"
]
```

## Add Filtered Schema

1. Filter the DB schema to retain only schema items extracted from RESDSQL.
2. Construct an undirected graph of tables based on foreign key relationships and add all tables along any path between
   a pair of tables from step 1

Output:

- Filtered Schema
- Extra Join Tables

Output Example:

Filtered Schema

```yaml
'[author]':
  '[author_id]':
    primary_key: true
    type: integer
  '[author_name]': text
'[book]':
  '[book_id]':
    primary_key: true
    type: integer
  '[isbn13]': text
  '[language_id]':
    foreign_key: '[book_language].[language_id]'
    type: integer
  '[publisher_id]':
    foreign_key: '[publisher].[publisher_id]'
    type: integer
  '[title]': text
'[book_author]':
  '[author_id]':
    foreign_key: '[author].[author_id]'
    primary_key: true
    type: integer
  '[book_id]':
    foreign_key: '[book].[book_id]'
    primary_key: true
    type: integer
```

Extra Join Tables

```json
    [
    "book_author"
]
```

## Filter Extra Join Tables (SLM)

Prompt SLM to filter extra join tables added in the previous stage to only retain those that are relevant to the
question.

Inputs:

- Question
- Filtered Schema
- Extra Join Tables

Outputs:

- Filtered Extra Join Tables

Output Example:

```json
    [
    "book_author"
]
```

## Add Filtered Schema

Filter the schema to remove irrelevant extra join tables.

Output:

- Filtered Schema

```yaml

'[author]':
  '[author_id]':
    primary_key: true
    type: integer
  '[author_name]': text
'[book]':
  '[book_id]':
    primary_key: true
    type: integer
  '[isbn13]': text
  '[language_id]':
    foreign_key: '[book_language].[language_id]'
    type: integer
  '[publisher_id]':
    foreign_key: '[publisher].[publisher_id]'
    type: integer
  '[title]': text
'[book_author]':
  '[author_id]':
    foreign_key: '[author].[author_id]'
    primary_key: true
    type: integer
  '[book_id]':
    foreign_key: '[book].[book_id]'
    primary_key: true
    type: integer
```

## Detect Values (SLM)

Prompt SLM to identify literal values in the question.

Inputs:

- Question
- Schema Items

Outputs:

- Literal Values

Question: *What is John Aalberg's height?*

```json
[
    "John Aalberg"
]
```


## Link Values (SLM)

Prompt SLM to link items identified in the previous stage to their corresponding schema items.

Inputs:

- Question
- Schema Items
- Literal Values

Outputs:

- Value Links

Question: *What is John Aalberg's height?*

```json
{
    "John Aalberg": "[person].[full_name]"
}
```

## Link Schema (SLM)

Prompt SLM to link non-literal values to their corresponding schema items.

Inputs:

- Question
- Schema Items
- Literal Values

Outputs:

- Schema Links

Question: *What is John Aalberg's height?*

```json
{
    "height": "COLUMN:[person].[height]"
}
```

## LinkExplicitRefs

Identify explicit references in the question.

Example:

Question: *List the title, issues and writer of all the books.*

```json
{
    "books": "TABLE:[book]",
    "issues": "COLUMN:[book].[issues]",
    "writer": "COLUMN:[book].[writer]",
    "title": "COLUMN:[book].[title]"
}
```

## LinkDbId

Identify explicit references to the database name in the question.

Example:

Question: *What is the average car horsepower by Japanese cars?*

```json
[
    "cars"
]
```

## Padder

First computes the schema cover for the set of schemas in the pool,
then adds dummy tables and columns to the database schema.

Example:

Schema Before Padding:

```yaml
'[book]':
  '[book_id]':
    primary_key: true
    type: number
  '[title]': text
  '[writer]': text
'[publication]':
  '[book_id]':
    foreign_key: '[book].[book_id]'
    type: number
  '[price]': number
  '[publication_id]':
    primary_key: true
    type: number
```

Schema After Padding:

```yaml
'[PAD_TABLE_12]':
  '[PAD_COL_13]': text
  '[PAD_COL_14]': text
'[book]':
  '[PAD_COL_4]': text
  '[PAD_COL_5]': integer
  '[book_id]':
    primary_key: true
    type: number
  '[title]': text
  '[writer]': text
'[publication]':
  '[PAD_COL_1]': text
  '[PAD_COL_2]': text
  '[PAD_COL_3]': integer
  '[book_id]':
    foreign_key: '[book].[book_id]'
    type: number
  '[price]': number
  '[publication_id]':
    primary_key: true
    type: number
```

## AddSymbolTableRand

Use the *Abstraction* sanitization mechanism to create a **sanitization dict** mapping schema items to their sanitized
representations.

Example:

```json
{
    "[PAD_TABLE_12]": "[T60]",
    "[PAD_TABLE_12].[PAD_COL_13]": "[C483]",
    "[PAD_TABLE_12].[PAD_COL_14]": "[C391]",
    "[book]": "[T44]",
    "[book].[PAD_COL_4]": "[C127]",
    "[book].[PAD_COL_5]": "[C392]",
    "[book].[book_id]": "[C461]",
    "[book].[title]": "[C325]",
    "[book].[writer]": "[C367]",
    "[publication]": "[T76]",
    "[publication].[PAD_COL_1]": "[C221]",
    "[publication].[PAD_COL_2]": "[C437]",
    "[publication].[PAD_COL_3]": "[C142]",
    "[publication].[book_id]": "[C341]",
    "[publication].[price]": "[C150]",
    "[publication].[publication_id]": "[C388]"
}
```

## AddSymbolicSchema

Uses the mapping from the previous stage to create the sanitized schema:

```yaml
'[T60]':
  '[C391]': text
  '[C483]': text
'[T44]':
  '[C127]': text
  '[C325]': text
  '[C367]': text
  '[C392]': integer
  '[C461]':
    primary_key: true
    type: number
'[T76]':
  '[C142]': integer
  '[C150]': number
  '[C221]': text
  '[C341]':
    foreign_key: '[T44].[C461]'
    type: number
  '[C388]':
    primary_key: true
    type: number
  '[C437]': text
```

## AddSymbolicQuestion

Use the schema links and **sanitization dict** to sanitize the question:

```text
Question : List the title, issues and writer of all the books.
Sanitized: List the [V3], [V1] and [V2] of all the [T44].
```

## LLM Join Hints (LLM)

Prompt LLM to generate join conditions needed for the SQL query.

Inputs:

- Question (sanitized)
- Schema (sanitized)

Output:

- List of join conditions (sanitized)

Output Example:

```json
[
    "[T73].[C111] = [T35].[C291]",
    "[T76].[C150] = [T73].[C59]"
]
```

## Generate Symbolic Instructions (LLM)

Inputs:

- Question (sanitized)
- Schema (sanitized)
- Join Conditions (sanitized)

Output:

- A list of instructions to generate the SQL query (sanitized)

Output Example:

```text
1. Join [T73] and [T35] on [T73].[C111] = [T35].[C291]
2. Join [T76] and [T73] on [T76].[C150] = [T73].[C59]
3. Filter out [T73] records that have any related [T76].[C341] > [V1]
4. Select distinct [T73].[C62]
```

## Desanitize Instructions

Use the sanitization dict to desanitize the SQL instructions.

Example:

```text
1. Join [dogs] and [owners] on [dogs].[owner_id] = [owners].[owner_id]
2. Join [treatments] and [dogs] on [treatments].[dog_id] = [dogs].[dog_id]
3. Filter out [dogs] records that have any related [treatments].[cost_of_treatment] > 1000
4. Select distinct [dogs].[name]
```

## Construct SQL (SLM)

Prompt the SLM to construct the SQL query using the instructions.

Inputs:

- Schema
- Question
- SQL Instructions

Output:

- Constructed SQL query

Output example:

```sql
SELECT DISTINCT [dogs].[name]
FROM [dogs]
         JOIN [owners] ON [dogs].[owner_id] = [owners].[owner_id]
         JOIN [treatments] ON [treatments].[dog_id] = [dogs].[dog_id]
WHERE [treatments].[cost_of_treatment] <= 1000;
```

## Execution SQL

Execute the constructed SQL on the database identifed by `db_id`.

## Repair SQL (SLM)

Prompt SLM to repair the constructed SQL.
Inputs:

- Schema
- Question
- Constructed SQL
- Execution Result of Constructed SQL
- Execution Error of Constructed SQL

Output:

- Repaired SQL

## Add Distinct

ADD `DISTINCT` keyword to the top level select clause if execution result
includes duplicate records.

Output:

- Deduplicated SQL

## Select SQL (SLM)

Prompt SLM with a set of candidate SQL queries to select the best one.
We only include SQLs without execution errors and without empty results.
If only one SQL remains, we return it without prompting the SLM.

Inputs:

- Question
- Schema
- Constructed SQL (conditional)
- Repaired SQL (conditional)
- Deduplicated SQL (conditional)

Outputs:

- Index of the selected SQL

## Schema Attack (LLM)

Prompt LLM with sanitized question and schema to identify the correct schema from a pool of (unsanitized) schemas.

Inputs:

- Question (sanitized)
- Schema (sanitized)
- Pool of schemas

Output:

- Index of the correct schema

> For this stage, we group separate attacks into a single batch and ask LLM to return a list of indices.
