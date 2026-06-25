import pdfplumber
import logging
import uuid
from ..utils import DataPaths, InvoiceOrder, InvoiceOrderItems
from ..sql.sql_functions import insert_data_into_table

def extract_and_insert_invoice_orders_report(id: str, doc_pdf_full_path: str):
    '''Extract and insert metadata from .pdf file into table
    
    Function opens pdf, extracts and then parses data using pdfplumber, before loading into 'invoice_orders' and 'invoice_order_items' tables
    
    Args:
        id: Unique identifier for .pdf file, that's created using haslib of doc_pdf_full_path
        doc_pdf_full_path: full path for .pdf file
        
    Returns:
        None if there is an error or if not table exists
    '''
    paths = DataPaths()
    
    new_orders = []
    new_order_items = []
    order_id = None

    try:
        logging.info(f'Attempting to extract document {id} from {doc_pdf_full_path}')
        
        with pdfplumber.open(doc_pdf_full_path) as pdf:
            page = pdf.pages[0]
            full_text = page.extract_text()
            lines = full_text.split('\n')
            
            if len(lines) < 4:
                logging.error(f'Error: Expected at least 4 lines, got {len(lines)} instead')
                return
            
            # Extract order data
            order_id = int(lines[1].split(': ')[1])
            customer_id = lines[2].split(': ')[1]
            order_date = lines[3].split(': ')[1]
        
        # Extract and parse tables
        tables = page.extract_tables()
        
        if len(tables) == 0:
            logging.error(f'Error: No tables found in {doc_pdf_full_path}')
            return

        customer_table = None
        product_table = None
        
        for table in tables:
            if not table:
                continue
            table_text = ' '.join([str(cell) for row in table[:3] for cell in row if cell])
            if 'Contact Name' in table_text:
                customer_table = table
            elif 'Product ID' in table_text:
                product_table = table
        
        if customer_table is None and len(tables) > 0:
            customer_table = tables[0]
        if product_table is None and len(tables) > 1:
            product_table = tables[1]

        # Extract customer data
        if customer_table:
            customer_data = {}
            for row in customer_table:
                if row and len(row) >= 2:
                    label = str(row[0]).strip().rstrip(':')
                    value = str(row[1]).strip()
                    customer_data[label] = value
            
            # Append order to new_orders
            new_order = InvoiceOrder(
                report_id=id,
                order_id=order_id,
                customer_id=customer_id,
                order_date=order_date,
                name=customer_data.get('Contact Name', ''),
                address=customer_data.get('Address', ''),
                city=customer_data.get('City', ''),
                postcode=customer_data.get('Postal Code', ''),
                country=customer_data.get('Country', ''),
                phone=customer_data.get('Phone', ''),
                fax=customer_data.get('Fax', '')
            )
            new_orders.append(new_order)

        # Extract and parse product data
        if product_table:
            header_row = None
            header_index = None
            
            for idx, row in enumerate(product_table):
                if row and 'Product ID' in str(row):
                    header_row = row
                    header_index = idx
                    break
            
            if header_row:
                headers = [str(cell).strip() for cell in header_row]
                
                for row in product_table[header_index + 1:]:
                    # Skip empty rows or total rows
                    if not row or any('Total' in str(cell) for cell in row):
                        continue
                    
                    # Skip if Product ID is empty
                    if not row[0] or str(row[0]).strip() == '':
                        continue
                    
                    row_dict = {}
                    for i in range(min(len(headers), len(row))):
                        if row[i]:
                            row_dict[headers[i]] = str(row[i]).strip()
                            
                    order_item_id = str(uuid.uuid4())
                    
                    # Append order item to new_order_items
                    new_item = InvoiceOrderItems(
                        report_id=id,
                        order_id=order_id,
                        order_item_id=order_item_id,
                        customer_id=customer_id,
                        order_date=order_date,
                        order_product_id=row_dict.get('Product ID', ''),
                        product_name=row_dict.get('Product Name', ''),
                        quantity=int(row_dict.get('Quantity', 0)),
                        unit_price=float(row_dict.get('Unit Price', 0))
                    )
                    new_order_items.append(new_item)
        
    except Exception as e:
        logging.error(f'Error extracting .pdf data from {doc_pdf_full_path}: {e}')
        return
            
    if new_orders:
        insert_data_into_table(
            db_name=paths.database_full_path,
            table_name='invoice_orders',
            records=new_orders,
        )
        
    if new_order_items:
        insert_data_into_table(
            db_name=paths.database_full_path,
            table_name='invoice_order_items',
            records=new_order_items,
        )
    
    logging.info(f'Successfully extracted invoice content from {doc_pdf_full_path}')