import re
from typing import Optional
import dateparser  

def extract_date_format(date_str):
    # 1. Let the library handle the heavy lifting / logic of finding the date
    dt = dateparser.parse(date_str)
    if not dt:
        return "Unknown Format"

    # 2. Extract the numbers in the original order they appeared
    segments = re.findall(r'\d+', date_str)

    layout = []
    date_format = date_str
    for seg in segments:
        val = int(seg)
        if val == dt.year:
            date_format = date_format.replace(seg, "YYYY", 1)
        elif val == dt.year % 100:
            date_format = date_format.replace(seg, "YY", 1)
        elif val == dt.day and val == dt.month:
            date_format = date_format.replace(seg, "MM", 1)
        elif val == dt.day:
            date_format = date_format.replace(seg, "DD", 1)
        elif val == dt.month:
            date_format = date_format.replace(seg, "MM", 1)
        elif val == dt.hour:
            date_format = date_format.replace(seg, "HH", 1)
        elif val == dt.minute:
            date_format = date_format.replace(seg, "mm", 1)
        elif val == dt.second:
            date_format = date_format.replace(seg, "ss", 1)
        else:
            return "Unknown Format"

    # Find original separator character (/, -, or .)
    # sep_match = re.search(r'\d+([^\d])\d+', date_str)
    # sep = sep_match.group(1) if sep_match else "-"
    return date_format


def remove_bracket(s: str) -> str:
    if s.startswith("[") and s.endswith("]"):
        return s[1:-1]
    return s


def unbracket_name(match: re.Match) -> str:
    name = match.group(1)
    if name.isidentifier():
        return name
    return f'"{name}"'


def remove_sql_brackets(sql: str) -> str:
    return re.sub(r"\[([^\[\]]+)\]", unbracket_name, sql)
