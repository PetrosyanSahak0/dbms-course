WITH monthly AS (
    SELECT
        DATE_TRUNC('month', invoice_date)::DATE AS month,
        COUNT(DISTINCT invoice_id) AS invoices,
        SUM(quantity) AS tracks_sold,
        ROUND(SUM(revenue), 2) AS monthly_revenue
    FROM 'results/raw/sales.parquet'
    GROUP BY 1
)
SELECT
    month,
    invoices,
    tracks_sold,
    monthly_revenue,
    ROUND(monthly_revenue - LAG(monthly_revenue) OVER (ORDER BY month), 2) AS mom_change,
    ROUND(SUM(monthly_revenue) OVER (ORDER BY month), 2) AS cumulative_revenue
FROM monthly
ORDER BY month;
