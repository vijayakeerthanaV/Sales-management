USE sales_management;

INSERT IGNORE INTO branches (branch_name, branch_admin_name) VALUES
('Chennai', 'Arun Kumar'),
('Delhi', 'Priya Sharma'),
('Bengaluru', 'Karthik Raj');

INSERT IGNORE INTO customer_sales
(branch_id, `date`, name, mobile_number, product_name, gross_sales)
VALUES
(1, '2026-11-01', 'Ravi', '9000000001', 'DS', 25000.00),
(1, '2026-11-05', 'Meena', '9000000002', 'DA', 18000.00),
(2, '2026-11-07', 'John', '9000000003', 'BA', 30000.00),
(3, '2026-11-10', 'Anitha', '9000000004', 'FSD', 42000.00),
(2, '2026-11-15', 'Kumar', '9000000005', 'DS', 12000.00);

-- Payment records can be inserted more than once for the same sale.
INSERT INTO payment_splits (sale_id, payment_date, amount_paid, payment_method)
SELECT 1, '2026-11-02', 10000.00, 'UPI'
WHERE NOT EXISTS (SELECT 1 FROM payment_splits WHERE sale_id=1 AND amount_paid=10000.00);

INSERT INTO payment_splits (sale_id, payment_date, amount_paid, payment_method)
SELECT 1, '2026-11-08', 5000.00, 'Cash'
WHERE NOT EXISTS (SELECT 1 FROM payment_splits WHERE sale_id=1 AND amount_paid=5000.00);

INSERT INTO payment_splits (sale_id, payment_date, amount_paid, payment_method)
SELECT 2, '2026-11-06', 18000.00, 'Card'
WHERE NOT EXISTS (SELECT 1 FROM payment_splits WHERE sale_id=2 AND amount_paid=18000.00);

INSERT INTO payment_splits (sale_id, payment_date, amount_paid, payment_method)
SELECT 3, '2026-11-08', 10000.00, 'UPI'
WHERE NOT EXISTS (SELECT 1 FROM payment_splits WHERE sale_id=3 AND amount_paid=10000.00);
