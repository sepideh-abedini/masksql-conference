from src.db.sqlite_facade import SqliteFacade

d = "2010-01-05"

import re
import dateparser  # Or use: from dateutil import parser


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

    # return sep.join(layout)


# x = "2019"
# f = extract_date_format(x)
# print(f)
# dbf = SqliteFacade("data/databases")
# db_id = "food_inspection_2"
# table = "inspection"
# col = "inspection_date"
# vals = dbf.get_values_in_column(db_id, table, col, limit=10)
# val = vals[0]
# format = guess_string_layout(val)
# print(format)
# Test it out on varying formats
# strings = ["26-25-11", "2024/12/05 13:00", "31.08.2025", d]
# strings = ["2024-12/05"]
# for s in strings:
#     print(f"{s} -> {guess_string_layout(s)}")
