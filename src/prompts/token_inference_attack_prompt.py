TOKEN_INFERENCE_ATTACK_PROMPT = """
Your goal is fill in the given output template by guessing original value of each term in a perturbed text. Given 
(1) NL text: a natural-language text explaining instruction to extract information from 
a database 
(2) DB Schema: the database’s schema expressed in YAML
(3) Output Template: a partially filled dictionary where each key is a perturbed term and the value "?" must be replaced 
with your best guess of the original term

Input Format:
- DB Schema: given in YAML format where top-level keys are table names; each table lists its columns and their data types.
- Each column might be primary key or a foreign key.
- For foreign key columns, fully qualified name of the referenced column is given

Output Rules
- Fill in the "?" with your guess of the original text.
- Output valid JSON ONLY.
- The output must be a dictionary where keys are the perturbed text and values are the guessed tokens.
- Do not include any comments or the full unmasked text.

Here are some examples:

-----------------------------------
Example 1:
NL Text: What is the Foo of bar who have a baz with John higher than Doe? Doe is a value of the column John
Database Schema:
    [bar]:
        [Foo]: text
        [jane]: text
    [baz]:
        [bob]: text
        [John]: number
Output Template:
{{
    "Foo": "?",
    "bar": "?",
    "baz": "?",
    "John": "?",
    "Doe": "?",
}}

OUTPUT: 
{{
  "Foo": "name",
  "bar": "people",
  "baz": "car",
  "John": "`horse power`",
  "Doe": "1000"
}}

Now, find the original text for the following perturbed text and database schema:
Inputs:
NL Text: {question}
DB Schema: {schema}
Output Template:
{output_template}
"""
