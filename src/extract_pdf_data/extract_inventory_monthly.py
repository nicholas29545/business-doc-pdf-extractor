import pdfplumber
import camelot
import logging
import pandas as pd
import re
from ..utils import DataPaths, InventoryMonthly
from ..sql.sql_functions import insert_data_into_table

def extract_and_insert_monthly_inventory_report(id: str, doc_pdf_full_path: str):
    '''Extract and insert metadata from .pdf file into table
    
    Function opens pdf, extracts and then parses data, using pdfplumber and camel, before loading into 'monthly' table
    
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
        
        # Get report date
        report_date = None
        with pdfplumber.open(doc_pdf_full_path) as pdf:
            page = pdf.pages[0]
            full_text = page.extract_text()
            
            # Check if we got any text
            if full_text and full_text.strip():
                lines = full_text.split('\n')
                if len(lines) > 0 and lines[0].strip():
                    report_date = lines[0].split(' ')[-1]

        # Extract tables
        tables = camelot.read_pdf(doc_pdf_full_path, flavor='stream', pages='1')
        
        if len(tables) == 0:
            logging.error(f'Error: No tables found in {doc_pdf_full_path}')
            return

        # Parse table
        inventory_table = tables[0].df
        inventory_clean = inventory_table.iloc[1:].copy()
        inventory_clean.columns = inventory_clean.iloc[0]
        inventory_clean = inventory_clean[1:].reset_index(drop=True)
        
        for _, row in inventory_clean.iterrows():
            # Get values with safe defaults
            product_raw = str(row.get('Product', '')).strip()
            if not product_raw:
                continue
                
            units_sold_raw = row.get('Units Sold')
            stock_raw = row.get('Units in Stock')
            price_raw = row.get('Unit Price')
            category = str(row.get('Category', '')).strip()
            
            # Extract units sold
            if pd.isna(units_sold_raw) or str(units_sold_raw).strip() == '':
                match = re.search(r'(\d+)$', product_raw)
                if match:
                    units_sold = int(match.group(1))
                    product = product_raw[:match.start()].strip()
                else:
                    units_sold = 0
                    product = product_raw
            else:
                units_sold = int(float(units_sold_raw)) if str(units_sold_raw).strip() else 0
                product = product_raw
            
            # Extract stock
            stock = int(float(stock_raw)) if pd.notna(stock_raw) and str(stock_raw).strip() else 0
            
            # Extract price
            price = float(str(price_raw).replace('$', '').replace(',', '')) if pd.notna(price_raw) and str(price_raw).strip() else 0.0

            # Append data to new_inventory
            new_inventory.append(InventoryMonthly(
                report_id=id,
                report_date=report_date,
                category=category,
                product=product,
                units_sold=units_sold,
                stock=stock,
                price=price
            ))
            
    except Exception as e:
        logging.error(f'Error extracting .pdf data from {doc_pdf_full_path}: {e}')
        return

    if new_inventory:
        insert_data_into_table(
            db_name=paths.database_full_path,
            table_name='inventory_monthly',
            records=new_inventory
        )
        logging.info(f'Successfully inserted {len(new_inventory)} records from {doc_pdf_full_path}')
    else:
        logging.error(f'No data extracted from {doc_pdf_full_path}')