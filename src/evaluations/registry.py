from src.evaluations.figure3 import Figure3a, Figure3b, Figure3c
from src.evaluations.table2 import Table2, Table2MinistralGpt
from src.evaluations.table3 import Table3, Table3Ds2
from src.evaluations.table4 import Table4, Table4Gold

TABLES = {table.name: table for table in [Table2, Table2MinistralGpt, Table3, Table3Ds2, Table4, Table4Gold]}

FIGURES = {figure.name: figure for figure in [Figure3a, Figure3b, Figure3c]}
