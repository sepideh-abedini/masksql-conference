DOMAIN_ATTACK_PROMPT = """
You are given a list of masked natural language (NL) questions and the masked database schema each question refers to. Table and column names are replaced with sanitized strings.

Your task is to guess the application domain of the database behind each masked question and schema.

Candidate Domains:
{domains}

Instructions (must follow exactly):
- For each pair, select your top {top_k} best guesses from the candidate list: {domains}, ranked from most to least likely.
- Output a JSON list of lists: one inner list of {top_k} distinct domain strings per pair, in the same order as the inputs.
- Each string must be copied exactly as it appears in the candidate list.
- Do NOT explain your reasoning.
- Do NOT include any extra text, formatting, or commentary.
- Make sure your output has {output_size} inner lists, each of size {top_k}.

Masked Questions List:
{masked_questions}

Masked Schemas List:
{masked_schemas}

**Output Format:**
A JSON list of {output_size} inner lists, each with {top_k} distinct strings from: {domains}, ranked most to least likely.

Example (for 2 pairs, each with 5 guesses):
[["sports", "entertainment", "business", "retail", "social media"], ["healthcare", "science", "government", "public safety", "human resources"]]
"""
