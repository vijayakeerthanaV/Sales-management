CREATE DATABASE IF NOT EXISTS sales_management;
USE sales_management;

CREATE TABLE IF NOT EXISTS branches (
    branch_id INT AUTO_INCREMENT PRIMARY KEY,
    branch_name VARCHAR(100) NOT NULL UNIQUE,
    branch_admin_name VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS customer_sales (
    sale_id INT AUTO_INCREMENT PRIMARY KEY,
    branch_id INT NOT NULL,
    `date` DATE NOT NULL,
    name VARCHAR(100) NOT NULL,
    mobile_number VARCHAR(15) NOT NULL UNIQUE,
    product_name VARCHAR(30) NOT NULL,
    gross_sales DECIMAL(12,2) NOT NULL,
    received_amount DECIMAL(12,2) NOT NULL DEFAULT 0.00,
    pending_amount DECIMAL(12,2)
        GENERATED ALWAYS AS (gross_sales - received_amount) STORED,
    status ENUM('Open','Close') NOT NULL DEFAULT 'Open',
    CONSTRAINT fk_sales_branch FOREIGN KEY (branch_id)
        REFERENCES branches(branch_id),
    CONSTRAINT chk_gross_sales CHECK (gross_sales >= 0),
    CONSTRAINT chk_received_amount CHECK (
        received_amount >= 0 AND received_amount <= gross_sales
    )
);

CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    branch_id INT NULL,
    role ENUM('Super Admin','Admin') NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    CONSTRAINT fk_users_branch FOREIGN KEY (branch_id)
        REFERENCES branches(branch_id)
);

CREATE TABLE IF NOT EXISTS payment_splits (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,
    sale_id INT NOT NULL,
    payment_date DATE NOT NULL,
    amount_paid DECIMAL(12,2) NOT NULL,
    payment_method ENUM('Cash','UPI','Card') NOT NULL,
    CONSTRAINT fk_payment_sale FOREIGN KEY (sale_id)
        REFERENCES customer_sales(sale_id) ON DELETE CASCADE,
    CONSTRAINT chk_amount_paid CHECK (amount_paid > 0)
);

DELIMITER $$

CREATE TRIGGER trg_payment_after_insert
AFTER INSERT ON payment_splits
FOR EACH ROW
BEGIN
    UPDATE customer_sales
    SET received_amount = (
        SELECT COALESCE(SUM(amount_paid), 0)
        FROM payment_splits
        WHERE sale_id = NEW.sale_id
    ),
    status = CASE
        WHEN (SELECT COALESCE(SUM(amount_paid), 0)
              FROM payment_splits WHERE sale_id = NEW.sale_id) >= gross_sales
        THEN 'Close' ELSE 'Open'
    END
    WHERE sale_id = NEW.sale_id;
END$$

CREATE TRIGGER trg_payment_after_update
AFTER UPDATE ON payment_splits
FOR EACH ROW
BEGIN
    UPDATE customer_sales
    SET received_amount = (
        SELECT COALESCE(SUM(amount_paid), 0)
        FROM payment_splits WHERE sale_id = NEW.sale_id
    ),
    status = CASE
        WHEN (SELECT COALESCE(SUM(amount_paid), 0)
              FROM payment_splits WHERE sale_id = NEW.sale_id) >= gross_sales
        THEN 'Close' ELSE 'Open'
    END
    WHERE sale_id = NEW.sale_id;

    IF OLD.sale_id <> NEW.sale_id THEN
        UPDATE customer_sales
        SET received_amount = (
            SELECT COALESCE(SUM(amount_paid), 0)
            FROM payment_splits WHERE sale_id = OLD.sale_id
        ),
        status = CASE
            WHEN (SELECT COALESCE(SUM(amount_paid), 0)
                  FROM payment_splits WHERE sale_id = OLD.sale_id) >= gross_sales
            THEN 'Close' ELSE 'Open'
        END
        WHERE sale_id = OLD.sale_id;
    END IF;
END$$

CREATE TRIGGER trg_payment_after_delete
AFTER DELETE ON payment_splits
FOR EACH ROW
BEGIN
    UPDATE customer_sales
    SET received_amount = (
        SELECT COALESCE(SUM(amount_paid), 0)
        FROM payment_splits WHERE sale_id = OLD.sale_id
    ),
    status = CASE
        WHEN (SELECT COALESCE(SUM(amount_paid), 0)
              FROM payment_splits WHERE sale_id = OLD.sale_id) >= gross_sales
        THEN 'Close' ELSE 'Open'
    END
    WHERE sale_id = OLD.sale_id;
END$$

DELIMITER ;
