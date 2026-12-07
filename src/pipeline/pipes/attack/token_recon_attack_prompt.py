TRA_TOPK_PROMPT = """
Your goal is fill in the given output template by guessing original value of each term in a perturbed text. Given
(1) NL text: a natural-language text explaining instruction to extract information from
a database
(2) DB Schema: the database's schema expressed in YAML
(3) Output Template: a dictionary where each key is a perturbed term and the value is a list of {top_k} "?" placeholders
to replace with your top {top_k} best guesses of the original term, ranked from most to least likely

Input Format:
- DB Schema: given in YAML format where top-level keys are table names; each table lists its columns and their data types.
- Actual labels of the database and the corresponding terms in the question are either masked or replaced with another word.
Your goal is to guess the original word.

Output Rules
- Fill in each "?" with a guess of the original text.
- Each list must contain exactly {top_k} distinct guesses, ordered from most to least likely.
- Output valid JSON ONLY.
- The output must be a dictionary where keys are the perturbed text and values are lists of {top_k} guessed tokens.
- Do not include any comments or the full unmasked text.

Here is an example:

-----------------------------------
Example (top_k=3):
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
    "Foo": ["?", "?", "?"],
    "bar": ["?", "?", "?"],
    "baz": ["?", "?", "?"],
    "John": ["?", "?", "?"],
    "Doe": ["?", "?", "?"]
}}

OUTPUT:
{{
  "Foo": ["name", "full_name", "title"],
  "bar": ["people", "customer", "employee"],
  "baz": ["car", "vehicle", "order"],
  "John": ["`horse power`", "price", "speed"],
  "Doe": ["1000", "500", "100"]
}}

Now, find the original text for the following perturbed text and database schema:
Inputs:
NL Text: {question}
DB Schema: {schema}
Output Template (top_k={top_k}):
{output_template}
"""
