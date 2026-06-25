import sqlite3
from pathlib import Path
import logging
from typing import List, Callable, Any
from dataclasses import astuple, fields

Record = Any 

def generate_insert_query(table_name: str, records: Record) -> str:
    '''Creates dynamic sql query for inserting data into database
    
    Args:
        table_name: Name of table that function will insert data into
        records: All data extracted from .pdf file
        
    Returns:
        Dyanmic string that will correctly insert data
    '''

    field_names = [f.name for f in fields(records)]
    columns = ', '.join(field_names)
    placeholders = ', '.join('?' * len(field_names))
    
    return f'INSERT INTO {table_name} ({columns}) VALUES ({placeholders})'

def insert_data_into_table(
    db_name: Path, 
    table_name: str, 
    records: List[Record], 
    transform_func: Callable[[Record], tuple] = astuple
):
    '''Insert data into table. Will use 'executemany' as more than one row will likely be inserted
    
    Args:
        db_name: Name of database
        table_name: Name of table
        records: List of record objects that will be inserted into db
        transform_func: Converts record into tuple
    '''

    if not records:
        logging.info('No records to insert')
        return

    try:
        query = generate_insert_query(table_name, records[0])
        
        data_to_insert = [transform_func(record) for record in records]

        with sqlite3.connect(db_name) as conn:
            cursor = conn.cursor()
            
            cursor.executemany(query, data_to_insert)
            
            conn.commit() 
            
            logging.info(f'Successfully inserted {cursor.rowcount} records into "{table_name}"')
            
    except sqlite3.Error as e:
        logging.error(f'Database error: {e}')
    except Exception as e:
        logging.error(f'Error: {e}') 