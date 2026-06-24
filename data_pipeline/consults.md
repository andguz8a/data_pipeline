1. Evolución mensual de ventas netas

sqlSELECT
    d.year,
    d.month,
    d.month_name,
    SUM(fs.net_revenue) AS ventas_netas
FROM fact_sales fs
JOIN dim_date d ON fs.date_key = d.date_key
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;

2. Categorías con mayor revenue bruto y mayor proporción de devoluciones

sqlSELECT
    p.category,
    SUM(fs.gross_revenue) AS revenue_bruto,
    COALESCE(SUM(fr.return_amount), 0) AS total_devoluciones,
    ROUND(
        COALESCE(SUM(fr.return_amount), 0) /
        NULLIF(SUM(fs.gross_revenue), 0) * 100, 2
    ) AS proporcion_devolucion_pct
FROM fact_sales fs
JOIN dim_product p ON fs.product_id = p.product_id
LEFT JOIN fact_returns fr ON fr.product_id = p.product_id
GROUP BY p.category
ORDER BY revenue_bruto DESC;

3. Top 10 productos con mayor revenue neto y top 10 con mayor tasa de devolución
sql-- Top 10 mayor revenue neto

SELECT
    p.stock_code,
    p.product_name,
    SUM(fs.net_revenue) AS revenue_neto
FROM fact_sales fs
JOIN dim_product p ON fs.product_id = p.product_id
GROUP BY p.stock_code, p.product_name
ORDER BY revenue_neto DESC
LIMIT 10;

-- Top 10 mayor tasa de devolución

SELECT
    p.stock_code,
    p.product_name,
    SUM(fs.quantity) AS unidades_vendidas,
    ABS(SUM(fr.quantity)) AS unidades_devueltas,
    ROUND(
        ABS(SUM(fr.quantity)) /
        NULLIF(SUM(fs.quantity), 0) * 100, 2
    ) AS tasa_devolucion_pct
FROM fact_sales fs
JOIN dim_product p ON fs.product_id = p.product_id
LEFT JOIN fact_returns fr ON fr.product_id = p.product_id
GROUP BY p.stock_code, p.product_name
HAVING SUM(fs.quantity) > 0
ORDER BY tasa_devolucion_pct DESC
LIMIT 10;

4. Países con más transacciones y ticket promedio

sqlSELECT
    fs.country,
    COUNT(DISTINCT fs.invoice_no) AS total_transacciones,
    ROUND(AVG(fs.gross_revenue), 2) AS ticket_promedio
FROM fact_sales fs
GROUP BY fs.country
ORDER BY total_transacciones DESC;

5. Diferencia entre clientes identificados y sin customer ID

sqlSELECT
    c.customer_type,
    COUNT(DISTINCT fs.invoice_no) AS total_transacciones,
    ROUND(AVG(fs.gross_revenue), 2) AS ticket_promedio,
    SUM(fs.gross_revenue) AS revenue_total
FROM fact_sales fs
JOIN dim_customer c ON fs.customer_key = c.customer_key
GROUP BY c.customer_type
ORDER BY revenue_total DESC;

6. Productos sin descripción consistente y total de códigos únicos
sql-- Productos con múltiples nombres para el mismo código

SELECT
    stock_code,
    COUNT(DISTINCT product_name) AS variaciones_nombre,
    STRING_AGG(DISTINCT product_name, ' | ') AS nombres
FROM dim_product
GROUP BY stock_code
HAVING COUNT(DISTINCT product_name) > 1
ORDER BY variaciones_nombre DESC;

-- Total de códigos únicos

SELECT COUNT(DISTINCT stock_code) AS total_codigos_unicos
FROM dim_product;