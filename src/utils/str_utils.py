import re
from typing import Optional


def find_str(text: str, s: str) -> Optional[str]:
    result = re.findall(
        rf'(?<!\w){re.escape(s)}(?!\w)',
        text,
        flags=re.IGNORECASE
    )
    if len(result) == 0:
        return None
    return result[-1]
