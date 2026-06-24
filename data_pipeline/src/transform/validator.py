import pandas as pd


def validate_unit_price(df: pd.DataFrame):
    """
    Regla:
    El precio unitario debe ser mayor que cero.

    Retorna:
    - registros válidos
    - registros rechazados
    """

    invalid_mask = df["unit_price"] <= 0

    rejected = df[invalid_mask].copy()

    if not rejected.empty:
        rejected["rejection_reason"] = (
            "INVALID_UNIT_PRICE"
        )

    valid = df[~invalid_mask].copy()

    return valid, rejected


def validate_invoice_date(df: pd.DataFrame):
    """
    Regla:
    La fecha debe existir y ser válida.
    """

    invalid_mask = df["invoice_date"].isna()

    rejected = df[invalid_mask].copy()

    if not rejected.empty:
        rejected["rejection_reason"] = (
            "INVALID_INVOICE_DATE"
        )

    valid = df[~invalid_mask].copy()

    return valid, rejected


def validate_stock_code(df: pd.DataFrame):
    """
    Regla:
    El código de producto no puede ser nulo.
    """

    invalid_mask = (
        df["stock_code"]
        .isna()
    )

    rejected = df[invalid_mask].copy()

    if not rejected.empty:
        rejected["rejection_reason"] = (
            "MISSING_STOCK_CODE"
        )

    valid = df[~invalid_mask].copy()

    return valid, rejected


def validate_description(df: pd.DataFrame):
    """
    Regla:
    Debe existir descripción.
    """

    invalid_mask = (
        df["description"]
        .isna()
    )

    rejected = df[invalid_mask].copy()

    if not rejected.empty:
        rejected["rejection_reason"] = (
            "MISSING_DESCRIPTION"
        )

    valid = df[~invalid_mask].copy()

    return valid, rejected


def validate_dataframe(df: pd.DataFrame):
    """
    Ejecuta todas las validaciones.
    """

    rejections = []

    validations = [
        validate_unit_price,
        validate_invoice_date,
        validate_stock_code,
        validate_description
    ]

    current_df = df.copy()

    for validation in validations:

        current_df, rejected = validation(
            current_df
        )

        if not rejected.empty:
            rejections.append(rejected)

    if rejections:

        rejected_df = pd.concat(
            rejections,
            ignore_index=True
        )

    else:

        rejected_df = pd.DataFrame()

    return current_df, rejected_df