from pathlib import Path
import sqlite3
import logging

def create_tables(db_name: Path, sql_full_path: Path):
    '''Create tables if they don't exist unless there is an error
    
    Args:
        db_name: name of database - check utils/paths.py for db name
        sql_full_path: full path to .sql script that creates schema
    '''
    try:
        with sqlite3.connect(db_name) as conn:
            with open(sql_full_path, 'r', encoding='utf-8') as file:
                sql_script = file.read()
            
            conn.executescript(sql_script)
            logging.info(f'Script successfully executed from {sql_full_path}')
        
    except sqlite3.Error as e:
        logging.error(f'Error: {e}')