-- ChurnSense AI Relational Database Schema

-- 1. Users table
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    salt TEXT NOT NULL,
    role TEXT NOT NULL, -- Admin, Manager, Analyst, Viewer
    email TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Customers table
CREATE TABLE IF NOT EXISTS customers (
    customer_id TEXT PRIMARY KEY,
    genero TEXT,
    idoso INTEGER,
    parceiro TEXT,
    dependentes TEXT,
    tempo_de_servico REAL,
    servico_telefone TEXT,
    multi_linhas TEXT,
    servico_internet TEXT,
    servico_seguranca_cyber TEXT,
    servico_backup TEXT,
    seguro_dispositivos TEXT,
    servico_suporte_tecnico TEXT,
    streaming_tv TEXT,
    streaming_filmes TEXT,
    contrato TEXT,
    billing_digital TEXT,
    metodo_pagamento TEXT,
    fatura_mensal REAL,
    fatura_total REAL,
    num_tickets REAL,
    num_tickets_tecnico REAL,
    segment TEXT,
    health_score REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Predictions table
CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id TEXT,
    prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    churn_probability REAL,
    churn_predicted INTEGER,
    risk_tier TEXT, -- High Risk, Medium Risk, Low Risk
    reason_for_churn TEXT,
    recommended_action TEXT,
    confidence_score REAL,
    revenue_impact REAL,
    FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
);

-- 4. Prediction History table (for tracking values over time)
CREATE TABLE IF NOT EXISTS prediction_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id TEXT,
    churn_probability REAL,
    predicted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
);

-- 5. Reports table
CREATE TABLE IF NOT EXISTS reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    file_type TEXT NOT NULL, -- PDF, Excel, CSV
    file_path TEXT NOT NULL,
    generated_by TEXT,
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 6. Audit Logs table
CREATE TABLE IF NOT EXISTS audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    action TEXT NOT NULL,
    details TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 7. Retention Campaigns table
CREATE TABLE IF NOT EXISTS retention_campaigns (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    description TEXT,
    discount_percent REAL,
    contract_required TEXT,
    active INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 8. Notifications table
CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    message TEXT NOT NULL,
    read INTEGER DEFAULT 0, -- 0 for false, 1 for true
    user_id INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(user_id) REFERENCES users(id)
);

-- 9. Uploaded Files table
CREATE TABLE IF NOT EXISTS uploaded_files (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    file_name TEXT NOT NULL,
    record_count INTEGER,
    uploaded_by TEXT,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status TEXT -- Success, Failed
);

-- 10. Model Versions table
CREATE TABLE IF NOT EXISTS model_versions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    version TEXT UNIQUE NOT NULL,
    model_type TEXT NOT NULL,
    accuracy REAL,
    f1_score REAL,
    auc_roc REAL,
    filepath TEXT NOT NULL,
    active INTEGER DEFAULT 0,
    trained_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 11. User Sessions table
CREATE TABLE IF NOT EXISTS user_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    token TEXT UNIQUE NOT NULL,
    login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    logout_time TIMESTAMP,
    active INTEGER DEFAULT 1
);

-- 12. Settings table
CREATE TABLE IF NOT EXISTS settings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    config_key TEXT UNIQUE NOT NULL,
    config_value TEXT NOT NULL
);

-- 13. Activity Logs table (to log page views and features selected)
CREATE TABLE IF NOT EXISTS activity_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    page_visited TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 14. Saved Dashboards table
CREATE TABLE IF NOT EXISTS saved_dashboards (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    query_params TEXT,
    created_by TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 15. Customer Notes table (logs comments made by account managers)
CREATE TABLE IF NOT EXISTS customer_notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id TEXT,
    note TEXT,
    created_by TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
);

-- 16. Customer Complaints table
CREATE TABLE IF NOT EXISTS customer_complaints (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id TEXT,
    category TEXT, -- Billing, Connection, Support Quality, Other
    description TEXT,
    status TEXT DEFAULT 'Open', -- Open, In Progress, Resolved
    opened_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP,
    FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
);

-- 17. Billing table (tracks financial metrics)
CREATE TABLE IF NOT EXISTS billing (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id TEXT,
    amount REAL,
    payment_status TEXT DEFAULT 'Paid', -- Paid, Pending, Overdue
    due_date TIMESTAMP,
    paid_date TIMESTAMP,
    FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
);

-- 18. Customer Segments table
CREATE TABLE IF NOT EXISTS customer_segments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    description TEXT,
    criteria_min_tenure REAL,
    criteria_min_charges REAL
);

-- Performance Optimized Indexes
CREATE INDEX IF NOT EXISTS idx_customers_segment ON customers(segment);
CREATE INDEX IF NOT EXISTS idx_predictions_customer ON predictions(customer_id);
CREATE INDEX IF NOT EXISTS idx_prediction_history_customer ON prediction_history(customer_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_user ON audit_logs(username);
CREATE INDEX IF NOT EXISTS idx_customer_notes_customer ON customer_notes(customer_id);
CREATE INDEX IF NOT EXISTS idx_billing_customer ON billing(customer_id);
CREATE INDEX IF NOT EXISTS idx_complaints_customer ON customer_complaints(customer_id);
