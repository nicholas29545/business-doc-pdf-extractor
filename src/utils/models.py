from dataclasses import dataclass

@dataclass
class DocumentMetadata:
    id: str
    name: str
    file_type: str
    subdirectory: str
    extension: str
    full_path: str
    created_at: str
    
@dataclass
class InventoryMonthlyCategory:
    report_id: str
    report_date: str
    category: str
    category_id: int
    product: str
    units_sold: int
    stock: int
    price: float
    
@dataclass
class InventoryMonthly:
    report_id: str
    report_date: str
    category: str
    product: str
    units_sold: int
    stock: int
    price: float
    
@dataclass
class InvoiceOrder:
    report_id: str
    order_id: int
    customer_id: str
    order_date: str
    name: str
    address: str
    city: str
    postcode: str
    country: str
    phone: str
    fax: str
    
@dataclass
class InvoiceOrderItems:
    report_id: str
    order_id: int
    order_item_id: str
    customer_id: str
    order_date: str
    order_product_id: int
    product_name: str
    quantity: int
    unit_price: float
    
@dataclass
class PurchaseOrder:
    report_id: str
    order_id: int
    order_date: str
    customer_name: str
    
@dataclass
class PurchaseOrderItems:
    report_id: str
    order_id: int
    order_item_id: str
    product_id: int
    product_name: str
    quantity: int
    unit_price: float
    
@dataclass
class ShippingOrder:
    report_id: str
    order_id: str
    ship_name: str
    ship_address: str
    ship_city: str
    ship_region: str
    ship_postcode: str
    ship_country: str
    customer_id: str
    customer_name: str
    employee_name: str
    shipper_id: int
    shipper_name: str
    order_date: str
    shipped_date: str
    total_price: float
    
@dataclass
class ShippingOrderItems:
    report_id: str
    order_id: str
    order_item_id: str
    product: str
    quantity: int
    unit_price: float
    total: float