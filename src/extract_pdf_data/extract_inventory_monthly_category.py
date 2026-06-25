import pdfplumber
import camelot
import logging
from ..utils import DataPaths, InventoryMonthlyCategory
from ..sql.sql_functions import insert_data_into_table

def extract_and_insert_monthly_category_inventory_report(id: str, doc_pdf_full_path: str):
    '''Extract and insert metadata from .pdf file into table
    
    Function opens pdf, extracts and then parses data, using pdfplumber and camel, before loading into 'monthly_category' table
    
    Args:
        id: Unique identifier for .pdf file, that's created using haslib of doc_pdf_full_path
        doc_pdf_full_path: full path for .pdf file
        
    Returns:
        None if there is an error or if not table exists
    '''
    paths = DataPaths()
    
    new_inventory = []

    try:
        logging.info(f'Attempting to extract document {id} from {doc_pdf_full_path}')
        with pdfplumber.open(doc_pdf_full_path) as pdf:
            page = pdf.pages[0]
            full_text = page.extract_text()
            lines = full_text.split('\n')
            
            if len(lines) < 3:
                logging.error(f'Error: Expected at least 3 lines, got {len(lines)} instead')
                return
            
            non_empty_lines = [line for line in lines if line.strip()]

            # Extract metadata
            report_date = non_empty_lines[0].split(' ')[-1] if lines[0] else None
            category = non_empty_lines[1].split(': ')[1] if ': ' in lines[1] else None
            category_id = non_empty_lines[2].split(': ')[1] if ': ' in lines[2] else '0'
        
        tables = camelot.read_pdf(doc_pdf_full_path, flavor='stream', pages='1')
        
        if len(tables) == 0:
            logging.error(f'Error: No tables found in {doc_pdf_full_path}')
            return

        # Parse table data
        inventory_table = tables[0].df
        inventory_clean = inventory_table.iloc[3:].copy()
        inventory_clean.columns = inventory_clean.iloc[0]
        inventory_clean = inventory_clean[1:].reset_index(drop=True)
        
        # Append data to new_inventory
        for _, row in inventory_clean.iterrows():
            new_inventory_item = InventoryMonthlyCategory(
                report_id=id,
                report_date=report_date,
                category=category,
                category_id=int(category_id),
                product=row['Product'],
                units_sold=int(row['Units Sold']),
                stock=int(row['Units in Stock']),
                price=float(row['Unit Price'])
            )
            new_inventory.append(new_inventory_item)
        
    except Exception as e:
        logging.error(f'Error extracting .pdf data: {e}')
        
    if new_inventory:
        insert_data_into_table(
            db_name=paths.database_full_path,
            table_name='inventory_monthly_category',
            records=new_inventory
        )
    
    logging.info(f'Successfully extracted inventory content from {doc_pdf_full_path}')