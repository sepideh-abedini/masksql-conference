import re

from src.pipeline.stage import update_and_validate

text = "3. Select [patients].[immunizations].[code], [patients].[patient], [f].[x].[z] (2026 - CAST(strftime('%Y', [patients].[birthdate]) AS INTEGER))"

updated_text = text

pattern = r"(.*)(\[\w+\])\.(\[\w+\])\.(\[\w+\])(.*)"
while re.search(pattern, updated_text, re.IGNORECASE):
    m = re.match(pattern, updated_text, re.IGNORECASE)
    if len(m.groups()) == 5:
        updated_text = re.sub(pattern, r'\1\3.\4\5', updated_text)

print(updated_text)

# print(m.groups()[0], m.groups()[1], m.groups()[2])
