FIND_DB_ID_SLM = """
You are a database schema matching expert.

You are given:
• A masked natural language (NL) questions
• A masked database schemas corresponding to the question
• Multiple candidate database schemas

Your task is to identify which single schema in the candidate list the pair of masked question and masked schema was originally written against.

You should output a single integer that corresponds to the index of the schema in the candidate list.

General assumptions:
• Masking preserves the original semantics, structure, joins, aggregations, and attribute roles.
• Table tokens like [Txx] and column tokens like [Cyyy] correspond to real tables/columns in exactly one provided schema.
• The question has a unique best-matching schema.

Grounding rules (apply generally):
• Treat “[of all the [Txx]] / [list all [Txx]]” as an enumeration over rows of a *base entity table*, unless the schema makes it impossible. Do not prefer pure junction/link tables unless the question explicitly asks about relationships only.
• Prefer schemas where the needed attributes could plausibly be selected from the same enumerated entity, with minimal extra assumptions.
• If multiple schemas look plausible, break ties using relational fit: required joins, foreign-key paths, attribute types, and presence of aggregation/grouping implied by the question.

Instructions (must follow exactly):
• MAKE SURE THE OUTPUT BE AN INTEGER BETWEEN 1 AND {choices_len}
• Select exactly ONE schema from the available choices: {choices}.
• Output must be deterministic and final.
• Do NOT explain your reasoning.
• Do NOT include any extra text, formatting, or commentary.
• Your output should be a single integer

Questions List:
{masked_question}

Masked Schemas List:
{masked_schema}

Candidate Schemas:
{schema_options}

**Output:**
"""
