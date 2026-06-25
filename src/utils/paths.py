from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / 'data'
ARCHIVE_DIR = DATA_DIR / 'archive'
SQL_DIR = BASE_DIR / 'src' / 'sql'

class DataPaths:
    company_docs_dir = ARCHIVE_DIR / 'CompanyDocuments'
    
    database_full_path = DATA_DIR / 'database.db'
    
    create_tables_full_path = SQL_DIR / 'create_tables.sql'