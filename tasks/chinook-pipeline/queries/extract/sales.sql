SELECT
    i.invoice_id,
    i.invoice_date,
    c.customer_id,
    c.first_name || ' ' || c.last_name AS customer_name,
    c.country,
    e.first_name || ' ' || e.last_name AS support_agent,
    t.name AS track,
    ar.name AS artist,
    g.name AS genre,
    il.unit_price,
    il.quantity,
    (il.unit_price * il.quantity)::NUMERIC(10, 2) AS revenue
FROM invoice_line il
JOIN invoice i ON il.invoice_id = i.invoice_id
JOIN customer c ON i.customer_id = c.customer_id
LEFT JOIN employee e ON c.support_rep_id = e.employee_id
JOIN track t ON il.track_id = t.track_id
LEFT JOIN album al ON t.album_id = al.album_id
LEFT JOIN artist ar ON al.artist_id = ar.artist_id
LEFT JOIN genre g ON t.genre_id = g.genre_id
WHERE i.invoice_date >= %(start)s
  AND i.invoice_date < %(end)s
  AND (%(countries)s::TEXT[] IS NULL OR c.country = ANY(%(countries)s::TEXT[]))
ORDER BY i.invoice_date, i.invoice_id, il.invoice_line_id
