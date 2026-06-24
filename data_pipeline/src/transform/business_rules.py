import pandas as pd


def separate_sales_and_returns(
    df: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Regla de negocio:

    quantity > 0  -> venta
    quantity <= 0 -> devolución/ajuste
    """

    sales_df = df[
        df["quantity"] > 0
    ].copy()

    returns_df = df[
        df["quantity"] <= 0
    ].copy()

    return sales_df, returns_df


def calculate_gross_revenue(
    df: pd.DataFrame
) -> pd.DataFrame:
    """
    Revenue bruto.
    """

    df = df.copy()

    df["gross_revenue"] = (
        df["quantity"]
        * df["unit_price"]
    )

    return df


def add_transaction_date(
    df: pd.DataFrame
) -> pd.DataFrame:
    """
    Fecha diaria para agregaciones.
    """

    df = df.copy()

    df["transaction_date"] = (
        df["invoice_date"]
        .dt.date
    )

    return df


def calculate_net_revenue(
    sales_df: pd.DataFrame,
    returns_df: pd.DataFrame
) -> pd.DataFrame:
    """
    Revenue neto por producto y día.

    net =
    ventas - devoluciones
    """

    sales_df = sales_df.copy()

    if returns_df.empty:

        sales_df["net_revenue"] = (
            sales_df["gross_revenue"]
        )

        return sales_df

    returns_summary = (

        returns_df

        .assign(
            return_value=
            abs(
                returns_df["quantity"]
            )
            * returns_df["unit_price"]
        )

        .groupby(
            [
                "stock_code",
                "transaction_date"
            ]
        )["return_value"]

        .sum()

        .reset_index()

    )

    sales_df = sales_df.merge(
        returns_summary,
        how="left",
        on=[
            "stock_code",
            "transaction_date"
        ]
    )

    sales_df["return_value"] = (
        sales_df["return_value"]
        .fillna(0)
    )

    sales_df["net_revenue"] = (
        sales_df["gross_revenue"]
        - sales_df["return_value"]
    )

    return sales_df


def remove_duplicates(
    df: pd.DataFrame
) -> pd.DataFrame:
    """
    Deduplicación entre fuentes.

    Se prioriza source_1
    sobre source_2.
    """

    df = df.copy()

    priority = {
        "sales_source_1": 1,
        "sales_source_2": 2
    }

    df["priority"] = (
        df["source_system"]
        .map(priority)
    )

    df = df.sort_values(
        "priority"
    )

    df = df.drop_duplicates(
        subset=[
            "invoice_no",
            "stock_code",
            "invoice_date",
            "quantity",
            "customer_id"
        ],
        keep="first"
    )

    df = df.drop(
        columns=["priority"]
    )

    return df


def apply_business_rules(
    df: pd.DataFrame
):
    """
    Pipeline completo de negocio.
    """

    df = remove_duplicates(df)

    sales_df, returns_df = (
        separate_sales_and_returns(df)
    )

    sales_df = (
        calculate_gross_revenue(
            sales_df
        )
    )

    returns_df = (
        calculate_gross_revenue(
            returns_df
        )
    )

    sales_df = (
        add_transaction_date(
            sales_df
        )
    )

    returns_df = (
        add_transaction_date(
            returns_df
        )
    )

    sales_df = (
        calculate_net_revenue(
            sales_df,
            returns_df
        )
    )

    return sales_df, returns_df