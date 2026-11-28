SELECT
    artist,
    COUNT(DISTINCT track) AS unique_tracks,
    SUM(quantity) AS tracks_sold,
    ROUND(SUM(revenue), 2) AS total_revenue,
    DENSE_RANK() OVER (ORDER BY SUM(revenue) DESC) AS artist_rank
FROM 'results/raw/sales.parquet'
WHERE artist IS NOT NULL
GROUP BY artist
ORDER BY total_revenue DESC, artist
LIMIT 15;
