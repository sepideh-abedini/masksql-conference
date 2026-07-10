SCRAMBLE_LINKS_PROMPT = """
You are an database schema matching expert. You are given a question template and a database schema 
and your goal is to find proper string replacement for each placeholder token in the template based on the given database schema.

Instructions:
- You should fill in the given dictionary template and output the complete JSON
- For each placeholder token in the question, find a proper string that fits in the question while matches the database schema
- There are three different placeholder tokens in the question:
    - Column placeholder: [C1], [C2], etc., these are references to database columns
    - Table placeholder: [T1], [T2], etc., these are references to database tables
    - Value placeholder: [V1], [V2], etc., these are references to cell values in the database
- Each string you find can be synonym or paraphrasing or even some word completely different. But in any case it should 
consistently match a reference in the database and also fits naturally in the question.
- Do not output any extr information or explanation
- Your output should be only a valid JSON

#####################################################################################################
Example:

### Question Template:
"What is the [C1] of [T1] that have an [C2] higher than [V1]"

### Schema:
Staff:
  age: number
  fname: string
  salary: number
  
### Output Template:
{{
    "[C1]": "firstname"
    "[C2]": "income"
    "[T1]": "staff"
    "[V1]": "1000USD"
}}
#####################################################################################################

Now fill in the dict for the following question and database schema:

**Question Template:**
{masked_question}

**Database Schema:**
{schema}

**Output Template:**
{output_template}

**Output:**
"""
