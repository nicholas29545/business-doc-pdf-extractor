import pdfplumber
import logging
import uuid
from src.utils import DataPaths, PurchaseOrder, PurchaseOrderItems
from ..sql.sql_functions import insert_data_into_table

def extract_and_insert_purchase_orders_report(id: str, doc_pdf_full_path: str):
    '''Extract and insert metadata from .pdf file into table
    
    Function opens pdf, extracts and then parses data using pdfplumber, before loading into 'purchase_orders' and 'purchase_order_items' tables
    
    Args:
        id: Unique identifier for .pdf file, that's created using haslib of doc_pdf_full_path
        doc_pdf_full_path: full path for .pdf file
        
    Returns:
        None if there is an error or if not table exists
    '''
    paths = DataPaths()
    
    new_orders = []
    new_order_items = []

    try:
        logging.info(f'Attempting to extract document {id} from {doc_pdf_full_path}')
        
        with pdfplumber.open(doc_pdf_full_path) as pdf:
            page = pdf.pages[0]
            full_text = page.extract_text()
            lines = full_text.split('\n')
            
            # Parse purchase order data
            parts = lines[2].split()
            order_id = parts[0]
            order_date = parts[1]
            customer_name = ' '.join(parts[2:])
            
            # Append purchase order to new_orders
            new_order = PurchaseOrder(
                report_id=id,
                order_id=int(order_id),
                order_date=order_date,
                customer_name=customer_name
            )
            new_orders.append(new_order)
            
            # Parse purchase order items data
            data_start_index = None
            for i, line in enumerate(lines):
                if 'Product ID:' in line and 'Product:' in line:
                    data_start_index = i + 1
                    break
            
            if data_start_index is None:
                logging.warning('Could not find table header')
                return
            
            for i in range(data_start_index, len(lines)):
                line = lines[i].strip()
                if not line or line.startswith('Page') or line == 'Products':
                    break
                
                parts = line.split()
                
                if len(parts) < 4:
                    logging.info(f'Skipping malformed line: {line}')
                    continue
                
                product_id = int(parts[0])
                quantity = int(parts[-2])
                unit_price = float(parts[-1])
                product_name = ' '.join(parts[1:-2])
                
                order_item_id = str(uuid.uuid4())
                
                # Append purchase order items to new_order_items
                new_order_item = PurchaseOrderItems(
                    report_id=id,
                    order_id=int(order_id),
                    order_item_id=order_item_id,
                    product_id=product_id,
                    product_name=product_name,
                    quantity=quantity,
                    unit_price=unit_price
                )
                new_order_items.append(new_order_item)
    
    except Exception as e:
        logging.error(f'Error extracting .pdf data from {doc_pdf_full_path}: {e}')
        return
    
    if new_orders:
        insert_data_into_table(
            db_name=paths.database_full_path,
            table_name='purchase_orders',
            records=new_orders
        )
        
    if new_order_items:
        insert_data_into_table(
            db_name=paths.database_full_path,
            table_name='purchase_order_items',
            records=new_order_items
        )
        
    logging.info(f'Successfully extracted purchase order content from {doc_pdf_full_path}')