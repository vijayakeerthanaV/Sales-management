USE sales_management;

-- 1. All customer sales
SELECT * FROM customer_sales;

-- 2. All branches
SELECT * FROM branches;

-- 3. All payment records
SELECT * FROM payment_splits;

-- 4. Open sales
SELECT * FROM customer_sales WHERE status = 'Open';

-- 5. Chennai branch sales
SELECT cs.* FROM customer_sales cs
JOIN branches b ON cs.branch_id = b.branch_id
WHERE b.branch_name = 'Chennai';

-- 6. Total gross sales
SELECT SUM(gross_sales) AS total_gross_sales FROM customer_sales;

-- 7. Total received
SELECT SUM(received_amount) AS total_received FROM customer_sales;

-- 8. Total pending
SELECT SUM(pending_amount) AS total_pending FROM customer_sales;

-- 9. Number of sales per branch
SELECT b.branch_name, COUNT(cs.sale_id) AS sales_count
FROM branches b LEFT JOIN customer_sales cs ON b.branch_id = cs.branch_id
GROUP BY b.branch_id, b.branch_name;

-- 10. Average gross sales
SELECT AVG(gross_sales) AS average_gross_sales FROM customer_sales;

-- 11. Sales with branch name
SELECT cs.*, b.branch_name FROM customer_sales cs
JOIN branches b ON cs.branch_id = b.branch_id;

-- 12. Sales and total payment received from payment_splits
SELECT cs.sale_id, cs.name, cs.gross_sales,
       COALESCE(SUM(ps.amount_paid), 0) AS total_paid
FROM customer_sales cs
LEFT JOIN payment_splits ps ON cs.sale_id = ps.sale_id
GROUP BY cs.sale_id, cs.name, cs.gross_sales;

-- 13. Branch-wise gross sales
SELECT b.branch_name, SUM(cs.gross_sales) AS branch_sales
FROM branches b JOIN customer_sales cs ON b.branch_id = cs.branch_id
GROUP BY b.branch_id, b.branch_name;

-- 14. Sales with payment method
SELECT cs.sale_id, cs.name, ps.payment_method, ps.amount_paid
FROM customer_sales cs
JOIN payment_splits ps ON cs.sale_id = ps.sale_id;

-- 15. Sales with branch admin name
SELECT cs.sale_id, cs.name, b.branch_name, b.branch_admin_name
FROM customer_sales cs JOIN branches b ON cs.branch_id = b.branch_id;

-- 16. Pending amount greater than 5000
SELECT * FROM customer_sales WHERE pending_amount > 5000;

-- 17. Top 3 highest gross sales
SELECT * FROM customer_sales ORDER BY gross_sales DESC LIMIT 3;

-- 18. Branch with highest gross sales
SELECT b.branch_name, SUM(cs.gross_sales) AS total_sales
FROM branches b JOIN customer_sales cs ON b.branch_id = cs.branch_id
GROUP BY b.branch_id, b.branch_name
ORDER BY total_sales DESC LIMIT 1;

-- 19. Monthly sales summary
SELECT YEAR(`date`) AS sales_year, MONTH(`date`) AS sales_month,
       SUM(gross_sales) AS monthly_sales
FROM customer_sales
GROUP BY YEAR(`date`), MONTH(`date`)
ORDER BY sales_year, sales_month;

-- 20. Payment method-wise collection
SELECT payment_method, SUM(amount_paid) AS total_collection
FROM payment_splits
GROUP BY payment_method;
