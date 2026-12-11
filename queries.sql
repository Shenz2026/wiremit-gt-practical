-- (a) Pending transfers older than one hour, with customer and recipient names.
SELECT t.id, c.name AS customer_name, r.name AS recipient_name,
       t.amount, t.fee, t.total, t.created_at
FROM transfers t
JOIN customers c ON c.id = t.customer_id
JOIN recipients r ON r.id = t.recipient_id AND r.customer_id = t.customer_id
WHERE t.status = 'PENDING' AND t.created_at < NOW() - INTERVAL '1 hour'
ORDER BY t.created_at ASC;

-- (b) Amount and fee totals per customer for the current calendar month, highest amount first.
SELECT c.id, c.name,
       COALESCE(SUM(t.amount), 0)::NUMERIC(12,2) AS total_amount,
       COALESCE(SUM(t.fee), 0)::NUMERIC(12,2) AS total_fees
FROM customers c
LEFT JOIN transfers t ON t.customer_id = c.id
  AND t.created_at >= DATE_TRUNC('month', CURRENT_TIMESTAMP)
  AND t.created_at < DATE_TRUNC('month', CURRENT_TIMESTAMP) + INTERVAL '1 month'
GROUP BY c.id, c.name
ORDER BY total_amount DESC, c.id;

-- (c) Customers who have never sent a transfer.
SELECT c.id, c.name, c.email
FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM transfers t WHERE t.customer_id = c.id)
ORDER BY c.id;
