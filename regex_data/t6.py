import sqlglot

from src.pipeline.pipes.experimental.construct_sql import fix_single_quote_in_str

sql = r"""SELECT CASE 
    WHEN EXISTS (
        SELECT 1 
        FROM [businesses]
        JOIN [violations] ON [violations].[business_id] = [businesses].[business_id]
        WHERE [businesses].[name] = 'AFC SUSHI @ MOLLIE STONES\' 2' 
          AND [violations].[risk_category] IN ('low risk', 'moderate risk', 'high risk')
    ) THEN [violations].[risk_category]
    ELSE 'NO RISK CATEGORY FOUND'
END"""
print(sql)

sql = fix_single_quote_in_str(sql)

print(sql)

