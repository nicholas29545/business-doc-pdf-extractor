from pathlib import Path
import sqlite3
import logging

def create_tables(db_name: Path, sql_full_path: Path):
    '''Create tables if they don't exist unless there is an error. Also checks for existing tables, and how many rows are in each table
    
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
            
            cursor = conn.cursor()
            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';"
            )
            tables = cursor.fetchall()
            
            if tables:
                logging.info(f"{'Table Name':<20} | {'Row Count'}")
                logging.info('-' * 30)
                
                for (table_name,) in tables:
                    cursor.execute(f'SELECT COUNT(*) FROM {table_name}')
                    count = cursor.fetchone()[0]
                    
                    log_msg = f'{table_name:<20} | {count}'
                    logging.info(log_msg)
            else:
                logging.info('No tables found')
        
    except sqlite3.Error as e:
        logging.error(f'Error: {e}')