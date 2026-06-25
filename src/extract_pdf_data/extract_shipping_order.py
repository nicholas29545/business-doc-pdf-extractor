import pdfplumber
import logging
import uuid
from src.utils import DataPaths, ShippingOrder, ShippingOrderItems
from ..sql.sql_functions import insert_data_into_table

def extract_and_insert_shipping_orders_report(id: str, doc_pdf_full_path: str):
    '''Extract and insert metadata from .pdf file into table
    
    Function opens pdf, extracts and then parses data using pdfplumber, before loading into 'shipping_orders' and 'shipping_order_items' tables
    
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
            # Extract data
            full_text = '\n'.join([page.extract_text() for page in pdf.pages])
            lines = full_text.split('\n')
            
            # Parse data
            order_id = lines[0].split(': ')[1]
            ship_name = lines[2].split(': ')[1]
            ship_address = lines[3].split(': ')[1]
            ship_city = lines[4].split(': ')[1]
            ship_region = lines[5].split(': ')[1]
            ship_postcode = lines[6].split(': ')[1]
            ship_country = lines[7].split(': ')[1]
            customer_id = lines[9].split(': ')[1]
            customer_name = lines[10].split(': ')[1]
            employee_name = lines[12].split(': ')[1]
            shipper_id = lines[14].split(': ')[1]
            shipper_name = lines[15].split(': ')[1]
            order_date = lines[17].split(': ')[1]
            shipped_date = lines[18].split(': ')[1]
            total_price = lines[-1].split(': ')[1]
            
            # Append new_order data
            new_order = ShippingOrder(
                report_id=id,
                order_id=order_id,
                ship_name=ship_name,
                ship_address=ship_address,
                ship_city=ship_city,
                ship_region=ship_region,
                ship_postcode=ship_postcode,
                ship_country=ship_country,
                customer_id=customer_id,
                customer_name=customer_name,
                employee_name=employee_name,
                shipper_id=shipper_id,
                shipper_name=shipper_name,
                order_date=order_date,
                shipped_date=shipped_date,
                total_price=total_price
            )
            new_orders.append(new_order)
            
            order_item_lines = lines[19:-2]     
            
            # Parse order items table
            for item in order_item_lines:
                if item.startswith('Product: '):
                    product = item.split(': ')[1]
                elif item.startswith('Quantity: '):
                    quantity = item.split(': ')[1]
                elif item.startswith('Unit Price: '):
                    unit_price = item.split(': ')[1]
                elif item.startswith('Total: '):
                    total = item.split(': ')[1]
                
                    order_item_id = str(uuid.uuid4())
                    
                    # Append new_order_item data
                    new_order_item = ShippingOrderItems(
                        report_id=id,
                        order_id=order_id,
                        order_item_id=order_item_id,
                        product=product,
                        quantity=quantity,
                        unit_price=unit_price,
                        total=total
                    )
                    new_order_items.append(new_order_item)

    except Exception as e:
        logging.error(f'Error extracting .pdf data from {doc_pdf_full_path}: {e}')
        
    if new_orders:
        insert_data_into_table(
            db_name=paths.database_full_path,
            table_name='shipping_orders',
            records=new_orders,
        )
        
    if new_order_items:
        insert_data_into_table(
            db_name=paths.database_full_path,
            table_name='shipping_order_items',
            records=new_order_items
        )
        
        logging.info(f'Successfully extracted shipping order content from {doc_pdf_full_path}')
