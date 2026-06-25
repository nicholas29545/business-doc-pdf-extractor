from pathlib import Path
import sqlite3
import logging

def get_existing_ids(db_name: Path) -> set:
    '''Fetch all existing IDs from 'metadata' table
    
    Args:
        db_name: Name of database
        
    Returns:
        Set containing all existing IDs, unless there is an error
    '''
    
    try:
        with sqlite3.connect(db_name) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT id FROM metadata')
            
            return {row[0] for row in cursor.fetchall()}
        
    except sqlite3.Error as e:
        logging.error(f'Error fetching existing IDs: {e}')
        
        return set() 