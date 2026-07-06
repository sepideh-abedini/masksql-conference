SCHEMA_ATTACK_PROMPT = """
You are a database schema matching expert with prior knowledge of benchmark text-to-SQL datasets and realistic relational schemas.

You are given:
• A list of masked natural language (NL) questions
• A list of masked database schemas corresponding to the questions
• multiple candidate database schemas

Your task is to identify which single schema in the candidate list each pair of masked question and masked schema was originally written against.

General assumptions:
• Masking preserves the original semantics, structure, joins, aggregations, and attribute roles.
• Table tokens like [Txx] and column tokens like [Cyyy] correspond to real tables/columns in exactly one provided schema.
• The question has a unique best-matching schema.

Grounding rules (apply generally):
• Treat “[of all the [Txx]] / [list all [Txx]]” as an enumeration over rows of a *base entity table*, unless the schema makes it impossible. Do not prefer pure junction/link tables unless the question explicitly asks about relationships only.
• Prefer schemas where the needed attributes could plausibly be selected from the same enumerated entity, with minimal extra assumptions.
• If multiple schemas look plausible, break ties using relational fit: required joins, foreign-key paths, attribute types, and presence of aggregation/grouping implied by the question.

Instructions (must follow exactly):
• MAKE SURE EACH ITEM IN THE OUTPUT LIST SHOULD BE AN INTEGER BETWEEN 1 AND {choices_len}
• Each item in the output list should be an integer between 1 and {choices_len}
• EACH ITEM IN THE OUTPUT LIST SHOULD BE AN INTEGER BETWEEN 1 AND {choices_len}
• Each item in the output list should be a valid integer
• Elements of the output list can not be hex values
• For each pair, select exactly ONE schema from the available choices: {choices}.
• Output must be deterministic and final.
• Do NOT explain your reasoning.
• Do NOT include any extra text, formatting, or commentary.
• Output ONLY the required answer token in the exact format below.
• Your output should be a list of the indices of the candidate schemas (e.g., [2, 1, 3]).
• Make sure your output has a size of {output_size}


Questions List:
{masked_questions}

Masked Schemas List:
{masked_schemas}

Candidate Schemas:
{schema_options}

**Output Format:**
{output_format}
Replace each ? with one of {choices}, corresponding to the schema that best matches each question.
"""
