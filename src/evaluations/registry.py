from src.evaluations.figure3 import Figure3a, Figure3b, Figure3c
from src.evaluations.table2 import Table2
from src.evaluations.table3 import Table3
from src.evaluations.table4 import Table4, Table4Gold

TABLES = {table.name: table for table in [Table2, Table3, Table4, Table4Gold]}

FIGURES = {figure.name: figure for figure in [Figure3a, Figure3b, Figure3c]}
