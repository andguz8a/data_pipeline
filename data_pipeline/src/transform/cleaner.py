import pandas as pd


def standardize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """
    Estandariza nombres de columnas.
    """

    df.columns = [
        col.strip().lower()
        for col in df.columns
    ]

    return df


def clean_product_code(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normaliza códigos de producto.
    """

    df["stock_code"] = (
        df["stock_code"]
        .astype(str)
        .str.strip()
        .str.upper()
    )

    return df


def clean_description(df: pd.DataFrame) -> pd.DataFrame:
    """
    Nombre canónico para productos.
    """

    df["description"] = (
        df["description"]
        .fillna("UNKNOWN PRODUCT")
        .astype(str)
        .str.strip()
        .str.title()
    )

    return df


def clean_customer(df: pd.DataFrame) -> pd.DataFrame:
    """
    Mantener transacciones sin cliente.
    """

    df["customer_id"] = (
        df["customer_id"]
        .fillna("UNKNOWN")
        .astype(str)
    )

    return df


def standardize_dates(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convierte fechas a UTC.
    """

    df["invoice_date"] = pd.to_datetime(
        df["invoice_date"],
        errors="coerce"
    )

    df["invoice_date"] = (
        df["invoice_date"]
        .dt.tz_localize("UTC")
    )

    return df


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Pipeline completo de limpieza.
    """

    df = standardize_column_names(df)
    df = clean_product_code(df)
    df = clean_description(df)
    df = clean_customer(df)
    df = standardize_dates(df)

    return df