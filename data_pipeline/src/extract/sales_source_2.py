import pandas as pd

from src.config.settings import SOURCE_2_FILE


def extract_sales_source_2() -> pd.DataFrame:
    """
    Extrae y normaliza la fuente histórica Excel.
    """

    df = pd.read_excel(SOURCE_2_FILE)

    df = df.rename(
        columns={
            "Invoice": "invoice_no",
            "StockCode": "stock_code",
            "Description": "description",
            "Quantity": "quantity",
            "InvoiceDate": "invoice_date",
            "Price": "unit_price",
            "Customer ID": "customer_id",
            "Country": "country"
        }
    )

    df["source_system"] = "sales_source_2"

    return df