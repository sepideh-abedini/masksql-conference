from src.pipeline.pipes.experimental.tmp_llm_gen import extract_code_block

text = """
The question involves [T3] who applied [V1] [T5] in [V2]. Here, [V1] is a value of [C16] in [T5], and [V2] is a value of [C17] in [T5]. To connect [T3] and [T5], we need to find a foreign key path.  
- [T5].[C15] is a foreign key to [T1].[C1].  
- [T4].[C11] is a foreign key to [T1].[C1].  
- [T4].[C12] is a foreign key to [T3].[C9].  

So the join path is:  
[T3] -> [T4] via [T3].[C9] = [T4].[C12]  
[T4] -> [T1] via [T4].[C11] = [T1].[C1]  
[T5] -> [T1] via [T5].[C15] = [T1].[C1]  

This allows us to join [T3] and [T5] through [T1] and [T4].  

Output:  
```json  
[  
  "[T3].[C9] = [T4].[C12]",  
  "[T4].[C11] = [T1].[C1]",  
  "[T5].[C15] = [T1].[C1]"  
]  
```
"""

join_hints = extract_code_block(text)
print(join_hints)
