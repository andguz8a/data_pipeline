import pandas as pd

from src.config.settings import SOURCE_1_FILE


def extract_sales_source_1() -> pd.DataFrame:
    """
    Extrae y normaliza la fuente data.csv
    """

    df = pd.read_csv(
        SOURCE_1_FILE,
        encoding="ISO-8859-1"
    )

    df = df.rename(
        columns={
            "InvoiceNo": "invoice_no",
            "StockCode": "stock_code",
            "Description": "description",
            "Quantity": "quantity",
            "InvoiceDate": "invoice_date",
            "UnitPrice": "unit_price",
            "CustomerID": "customer_id",
            "Country": "country"
        }
    )

    df["source_system"] = "sales_source_1"

    return df