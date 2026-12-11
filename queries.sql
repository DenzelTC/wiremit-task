-- PENDING for more than 1 hour
2 SELECT t.id, c.name AS customer, r.name AS recipient, t.amount, t.fee, t.total,
t.created_at
3 FROM transfers t
4 JOIN customers c ON c.id = t.customer_id
5 JOIN recipients r ON r.id = t.recipient_id
6 WHERE t.status = 'PENDING' AND t.created_at < NOW() - INTERVAL '1 hour';
7
8 -- The total amount and fees calculated per customer this month, highest first
9 SELECT c.id, c.name, SUM(t.amount) AS total_amount, SUM(t.fee) AS total_fees
10 FROM customers c
11 JOIN transfers t ON t.customer_id = c.id
12 WHERE t.created_at >= DATE_TRUNC('month', NOW())
13 GROUP BY c.id, c.name
14 ORDER BY total_amount DESC;
15
16 --  Customers whoe never sent a transfer
17 SELECT c.* FROM customers c LEFT JOIN transfers t ON t.customer_id = c.id WHERE t.id IS
NULL;