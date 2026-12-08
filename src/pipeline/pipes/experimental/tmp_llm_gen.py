import re


def extract_code_block(text: str) -> str | None:
    m = re.search(r".*```(?:\w+)?(.*)```.*", text, re.DOTALL)
    return m.group(1) if m else None
