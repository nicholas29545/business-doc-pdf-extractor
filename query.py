import sqlite3
import pandas as pd
from src.utils import DataPaths

paths = DataPaths()
conn = sqlite3.connect(paths.database_full_path)

tables = [
    'metadata',
    'inventory_monthly_category',
    'inventory_monthly',
    'invoice_orders',
    'invoice_order_items',
    'purchase_orders',
    'purchase_order_items',
    'shipping_orders',
    'shipping_order_items'
]

for i, table in enumerate(tables, start=1):
    print(f'{i}. {table}')

try:
    select_option = int(input('Select table: '))
    
    if 1 <= select_option <= len(tables):
        selected_table_name = tables[select_option - 1]
        
        query = f'SELECT * FROM {selected_table_name}'
        
        pd.options.display.max_columns = None
        # pd.options.display.max_colwidth = None
        
        table = pd.read_sql_query(query, conn)
        print(table)
    else:
        print('Invalid number')
        
except ValueError:
    print('Please enter valid integer')
finally:
    conn.close()   