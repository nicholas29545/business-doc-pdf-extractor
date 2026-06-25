from pathlib import Path
import os
from datetime import datetime
import hashlib
import logging
from .utils import DocumentMetadata
from .extract_pdf_data import *
from .sql.sql_functions import get_existing_ids

def extract_metadata_and_pdf_data(db_name: str, company_docs_dir: Path):
    '''Iterate through list of existing IDs for each documents, then extract metadata, pdf data from each .pdf file then insert pdf data into db
    
    This function scans 'metadata' table in the database for any existing IDs (unique ID created using hashlib of the full path to the file)
    The function will then skip any rows that already have an existing ID
    Metadata is extracted from the file path, so we know what the type of document is, as well as the name, extension, and subdirectory
    Data from the .pdf file is extracted, depending on the name of subdirectory. There are 4 types of documents:
        - monthly
        - monthly-Category
        - invoices
        - PurchaseOrders
        - ShippingOrders
        
    Finally, function returns document metadata
    
    Args:
        db_name: Name of database
        company_docs_dir: Path to folder containing all .pdf documents
        
    Returns:
        document_metadata: List of dictionaries of all new metadata, if new metadata exists
    '''
    
    extension = '.pdf'
    
    existing_ids = get_existing_ids(db_name)
    logging.info(f'Found {len(existing_ids)} existing rows in "metadata"')
    
    document_metadata = []
        
    total_files = 0
    for root, _, files in os.walk(company_docs_dir):
        total_files += sum(1 for f in files if f.endswith(extension))
    
    files_processed = 0
    files_skipped = 0

    for root, _, files in os.walk(company_docs_dir):
        for filename in files:
            if not filename.endswith(extension):
                continue
                    
            doc_pdf_full_path = str(Path(root) / filename)
            id = hashlib.sha256(doc_pdf_full_path.encode('utf-8')).hexdigest()[:8]

            if id in existing_ids:
                files_skipped += 1
                continue
                
            parts = Path(doc_pdf_full_path).parts
            if len(parts) < 5:
                continue
            
            name = Path(doc_pdf_full_path).stem
            file_type = parts[3]
            subdirectory = parts[-2]
            
            current_time = datetime.now().isoformat()
            
            record = DocumentMetadata(
                id=id,
                name=name,
                file_type=file_type,
                subdirectory=subdirectory,
                extension=extension,
                full_path=doc_pdf_full_path,
                created_at=current_time
            )
            
            document_metadata.append(record)
            
            if subdirectory == 'monthly':
                extract_and_insert_monthly_inventory_report(id, doc_pdf_full_path)          
            if subdirectory == 'monthly-Category':
                extract_and_insert_monthly_category_inventory_report(id, doc_pdf_full_path)
            elif subdirectory == 'invoices':
                extract_and_insert_invoice_orders_report(id, doc_pdf_full_path)
            elif subdirectory == 'PurchaseOrders':
                extract_and_insert_purchase_orders_report(id, doc_pdf_full_path)
            else:
                extract_and_insert_shipping_orders_report(id, doc_pdf_full_path)
            
            files_processed += 1
            logging.info(f'Processed: {files_processed} of {total_files} (skipped {files_skipped}): {name} from {subdirectory}')

    if files_processed > 0:
        return document_metadata
    else:
        logging.info('No new documents to save')