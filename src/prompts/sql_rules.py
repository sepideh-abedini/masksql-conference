from sqlite3 import SQLITE_CONSTRAINT_UNIQUE

SQL_CONSTRUCTION_RULES = """
**Filtering Rules**
1. Filter [T].[C] = '[V]'
2. Filter [T].[C] = [V]
3. Filter [T].[C] >= [V]
4. Filter [T].[C] <= [V]
5. Filter [T].[C] > [V]
6. Filter [T].[C] < [V]
7. Filter [T].[C] BETWEEN [V1] AND [V2]
8. Filter [T].[C] LIKE '[V]%'
9. Filter [T].[C] IN ([V1], [V2], ...)
10. Filter [T].[C1] = '[V1]' OR [T].[C1] = '[V2]'
11. Filter [T].[C] IS NULL
12. Filter [T].[C] IS NOT NULL
13. Filter STRFTIME('%Y', [T].[C]) = '[V]'
14. Filter SUBSTR([T].[C], [start], [length]) = '[V]'
15. Filter [T1].[C1] = [T2].[C2] 

**Join Rules**
16. Join [T1] and [T2] on [T1].[C1] = [T2].[C2]
17. Left Join [T1] and [T2] on [T1].[C1] = [T2].[C2]
18. Join [T1], [T2], and [T3] through chained keys: [T1].[C1] = [T2].[C2], [T2].[C3] = [T3].[C4]

**Selection Rules**
20. Select [T].[C] from [T]
21. Select distinct [T].[C] from [T]
22. Select [T1].[C1], [T2].[C2], ... from joined tables
23. Select all columns from [T]
24. Select [T].[C] as [alias]

**Aggregation Rules**
25. Count rows from [T]
26. Count distinct [T].[C] from [T]
27. Sum [T].[C] from [T]
28. Calculate the average of [T].[C] from [T]
29. Find the maximum value of [T].[C] using MAX aggregation
30. Find the minimum value of [T].[C] using MIN aggregation
31. Calculate SUM(CASE WHEN [T].[C] = [V] THEN 1 ELSE 0 END)
32. Calculate AVG([T].[C]) as SUM([T].[C]) / COUNT(DISTINCT [T].[C2])

**Post-Aggregation Filtering (Having-style)**
33. Filter [T] rows where [T].[C] equals the maximum/minimum value found in a prior step
34. Filter groups where COUNT([T].[C]) > [V]

**Grouping and Ordering Rules**
35. Group by [T].[C1], [T].[C2], ...
36. Count rows of [T2] as total_count for each group
37. Order groups/rows by [T].[C] ascending
38. Order groups/rows by [T].[C] descending
39. Limit the result to [N] rows
40. Select the top row after ordering and limiting (Top-N pattern)

**Set / Combination Rules**
41. Combine multiple filtered value sets using UNION to get distinct [T].[C] values
42. Subtract value2 from value1 to get the difference (arithmetic between two filtered scalar results)
43. Divide [aggregate1] by [aggregate2] to compute a ratio/average
44. Multiply [aggregate] by [factor] to compute a threshold/percentage value
45. Calculate percentage as (numerator_count * 100.0) / denominator_count

**Existence / Null-Check Rules**
49. Left join [T1] and [T2] on [T1].[C1] = [T2].[C2]; Filter rows where [T2].[C] IS NULL to detect non-existence
50. Select distinct [T].[C] from filtered/joined rows to check existence

**Nested Max/Min Pattern**
51. Find the maximum/minimum value of [T].[C] using aggregation; Filter [T] rows where [T].[C] equals that value; Select [T].[C2] from the filtered rows

**Multi-Step Ranking Pattern**
52. Select distinct [T].[C] ordered by [T].[C2] descending; Identify the Nth highest value; Filter rows where [T].[C2] equals that value

**Compound Percentage Pattern**
53. Count total rows matching condition A as denominator; Count rows matching condition A and B as numerator; Calculate percentage as (numerator * 100.0) / denominator

"""
