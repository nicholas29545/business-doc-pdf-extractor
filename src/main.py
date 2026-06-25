from src.utils import DataPaths
from .sql.sql_functions import create_tables, insert_data_into_table
from .extract_metadata import extract_metadata_and_pdf_data

def main():
    '''Create database tables if they don't exist, extract all metadata, and finally insert into SQLite database'''
    paths = DataPaths()
    
    create_tables(db_name=paths.database_full_path, sql_full_path=paths.create_tables_full_path)
    
    document_metadata = extract_metadata_and_pdf_data(db_name=paths.database_full_path, company_docs_dir=paths.company_docs_dir)
    
    if document_metadata:
        insert_data_into_table(
            db_name=paths.database_full_path,
            table_name='metadata',
            records=document_metadata
        )