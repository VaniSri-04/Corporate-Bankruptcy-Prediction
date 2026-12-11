
USE corporate_distress_db;

-- 1. Polish Bankruptcy Financial Dataset
CREATE TABLE IF NOT EXISTS polish_financials (
    record_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    dataset_year TINYINT NOT NULL,

    Attr1 DOUBLE,
    Attr2 DOUBLE,
    Attr3 DOUBLE,
    Attr4 DOUBLE,
    Attr5 DOUBLE,
    Attr6 DOUBLE,
    Attr7 DOUBLE,
    Attr8 DOUBLE,
    Attr9 DOUBLE,
    Attr10 DOUBLE,
    Attr11 DOUBLE,
    Attr12 DOUBLE,
    Attr13 DOUBLE,
    Attr14 DOUBLE,
    Attr15 DOUBLE,
    Attr16 DOUBLE,
    Attr17 DOUBLE,
    Attr18 DOUBLE,
    Attr19 DOUBLE,
    Attr20 DOUBLE,
    Attr21 DOUBLE,
    Attr22 DOUBLE,
    Attr23 DOUBLE,
    Attr24 DOUBLE,
    Attr25 DOUBLE,
    Attr26 DOUBLE,
    Attr27 DOUBLE,
    Attr28 DOUBLE,
    Attr29 DOUBLE,
    Attr30 DOUBLE,
    Attr31 DOUBLE,
    Attr32 DOUBLE,
    Attr33 DOUBLE,
    Attr34 DOUBLE,
    Attr35 DOUBLE,
    Attr36 DOUBLE,
    Attr37 DOUBLE,
    Attr38 DOUBLE,
    Attr39 DOUBLE,
    Attr40 DOUBLE,
    Attr41 DOUBLE,
    Attr42 DOUBLE,
    Attr43 DOUBLE,
    Attr44 DOUBLE,
    Attr45 DOUBLE,
    Attr46 DOUBLE,
    Attr47 DOUBLE,
    Attr48 DOUBLE,
    Attr49 DOUBLE,
    Attr50 DOUBLE,
    Attr51 DOUBLE,
    Attr52 DOUBLE,
    Attr53 DOUBLE,
    Attr54 DOUBLE,
    Attr55 DOUBLE,
    Attr56 DOUBLE,
    Attr57 DOUBLE,
    Attr58 DOUBLE,
    Attr59 DOUBLE,
    Attr60 DOUBLE,
    Attr61 DOUBLE,
    Attr62 DOUBLE,
    Attr63 DOUBLE,
    Attr64 DOUBLE,

    class TINYINT NOT NULL,

    CHECK (dataset_year BETWEEN 1 AND 5),
    CHECK (class IN (0, 1)),

    INDEX idx_polish_year (dataset_year),
    INDEX idx_polish_class (class)
);


-- 2. IBBI Liquidation Dataset
CREATE TABLE IF NOT EXISTS ibbi_liquidation (
    record_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    serial_number INT,
    cin VARCHAR(30),
    corporate_debtor VARCHAR(500),
    triggered_by VARCHAR(100),
    nclt_bench VARCHAR(150),
    defunct_status VARCHAR(20),
    insolvency_start_date DATE,
    liquidation_order_date DATE,

    total_admitted_claims DOUBLE,
    admitted_claims_fc DOUBLE,
    admitted_claims_oc DOUBLE,
    resolution_plans_received INT,
    highest_resolution_value DOUBLE,

    INDEX idx_liquidation_cin (cin),
    INDEX idx_liquidation_bench (nclt_bench),
    INDEX idx_liquidation_date (liquidation_order_date)
);


-- 3. IBBI Resolution Dataset
CREATE TABLE IF NOT EXISTS ibbi_resolution (
    record_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    serial_number INT,
    cin VARCHAR(30),
    corporate_debtor VARCHAR(500),
    triggered_by VARCHAR(100),
    nclt_bench VARCHAR(150),
    defunct_status VARCHAR(20),
    insolvency_start_date DATE,
    resolution_approval_date DATE,

    total_admitted_claims DOUBLE,
    admitted_claims_fc DOUBLE,
    admitted_claims_oc DOUBLE,
    liquidation_value DOUBLE,
    realisable_amount_fc DOUBLE,
    realisable_amount_oc DOUBLE,

    INDEX idx_resolution_cin (cin),
    INDEX idx_resolution_bench (nclt_bench),
    INDEX idx_resolution_date (resolution_approval_date)
);


-- Verify table creation
SHOW TABLES;

DESCRIBE polish_financials;
DESCRIBE ibbi_liquidation;
DESCRIBE ibbi_resolution;
