SELECT
    country,
    COUNT(DISTINCT invoice_id) AS invoices,
    SUM(quantity) AS tracks_sold,
    ROUND(SUM(revenue), 2) AS total_revenue,
    ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 2) AS revenue_share_pct,
    RANK() OVER (ORDER BY SUM(revenue) DESC) AS revenue_rank
FROM 'results/raw/sales.parquet'
GROUP BY country
ORDER BY total_revenue DESC, country;
