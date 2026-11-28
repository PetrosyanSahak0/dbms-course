SELECT
    COALESCE(support_agent, 'Unassigned') AS support_agent,
    COUNT(DISTINCT customer_id) AS customers_served,
    COUNT(DISTINCT invoice_id) AS invoices,
    SUM(quantity) AS tracks_sold,
    ROUND(SUM(revenue), 2) AS total_revenue,
    ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 2) AS revenue_share_pct,
    RANK() OVER (ORDER BY SUM(revenue) DESC) AS agent_rank
FROM 'results/raw/sales.parquet'
GROUP BY support_agent
ORDER BY total_revenue DESC, support_agent;
