import sqlite3
import os
import pandas as pd
from typing import List, Dict, Any, Optional
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'churnsense.db')

def get_db_connection() -> sqlite3.Connection:
    """Returns a SQLite connection object with dict factory set."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db() -> None:
    """Initializes the SQLite database tables and seeds defaults."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Create Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            role TEXT NOT NULL, -- Admin, Manager, Analyst, Viewer
            email TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 2. Create Customers table
    cursor.execute("""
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
        )
    """)

    # 3. Create Predictions table
    cursor.execute("""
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
        )
    """)

    # 4. Create Retention Campaigns table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS retention_campaigns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            description TEXT,
            discount_percent REAL,
            contract_required TEXT, -- Month-to-month, 1 Year, 2 Years
            active INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 5. Create Audit Logs table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            action TEXT NOT NULL,
            details TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 6. Create Model Versions table
    cursor.execute("""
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
        )
    """)

    # 7. Create Settings table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            config_key TEXT UNIQUE NOT NULL,
            config_value TEXT NOT NULL
        )
    """)

    # 8. Create Customer Notes table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customer_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT,
            note TEXT,
            created_by TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
        )
    """)

    # 9. Create Prediction History table (for tracking churn probability over time)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS prediction_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT,
            churn_probability REAL,
            predicted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
        )
    """)

    # 10. Create Billing table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS billing (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT,
            amount REAL,
            payment_status TEXT DEFAULT 'Paid',
            due_date TIMESTAMP,
            paid_date TIMESTAMP,
            FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
        )
    """)

    # Default Settings
    cursor.execute("INSERT OR IGNORE INTO settings (config_key, config_value) VALUES ('risk_threshold', '0.5')")

    # Default Campaigns
    default_campaigns = [
        ("Off-Contract Renewal Discount", "Offer a 20% discount on 1-year contract extension for month-to-month subscribers with high risk.", 20.0, "1 Ano"),
        ("Premium Tech Support Bundle", "Provide free dedicated tech support line to customers with higher technical support tickets.", 0.0, "Month-to-month"),
        ("Value Upgrade Offer", "Offer 10% loyalty discount and free installation of backup/security services.", 10.0, "2 Anos"),
        ("VIP OTT Promotion", "Gift 3-month free OTT subscription bundle for VIP premium high-value tier.", 0.0, "Month-to-month")
    ]
    for name, desc, disc, contr in default_campaigns:
        cursor.execute("INSERT OR IGNORE INTO retention_campaigns (name, description, discount_percent, contract_required) VALUES (?, ?, ?, ?)", 
                       (name, desc, disc, contr))

    conn.commit()
    conn.close()

def seed_customers_from_csv(csv_path: str) -> int:
    """Seeds the customers table with records from the CSV file if table is empty."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check if empty
    cursor.execute("SELECT COUNT(*) FROM customers")
    if cursor.fetchone()[0] > 0:
        conn.close()
        return 0 # Already seeded
        
    if not os.path.exists(csv_path):
        conn.close()
        return -1
        
    try:
        df = pd.read_csv(csv_path, sep=';')
        
        # Simple parsing & cleaning matching notebook
        df['FaturaTotal'] = pd.to_numeric(df['FaturaTotal'], errors='coerce')
        df['tempoDeServico'] = df['tempoDeServico'].abs().fillna(35)
        df['FaturaMensal'] = df['FaturaMensal'].abs().fillna(66)
        df['FaturaTotal'] = df['FaturaTotal'].abs().fillna(2275)
        df['NumTickets'] = df['NumTickets'].fillna(0)
        df['NumTicketsTecnico'] = df['NumTicketsTecnico'].fillna(0)
        df['genero'] = df['genero'].fillna('Masculino')
        df['idoso'] = df['idoso'].fillna(0).astype(int)
        df['parceiro'] = df['parceiro'].fillna('Não')
        df['dependentes'] = df['dependentes'].fillna('Não')
        df['ServicoTelefone'] = df['ServicoTelefone'].fillna('Sim')
        df['MultiLinhas'] = df['MultiLinhas'].fillna('Não')
        
        # Categoricals defaults
        for col in ['ServicoInternet', 'ServicoSegurancaCyber', 'ServicoBackup', 'SeguroDispositivos', 'ServicoSuporteTecnico', 'StreamingTV', 'StreamingFilmes']:
            df[col] = df[col].fillna('Não')
            df[col] = df[col].replace('Sem serviço de internet', 'Não')
            df[col] = df[col].replace('Sem serviço de telefone', 'Não')
            
        df['Contrato'] = df['Contrato'].fillna('Mensal')
        df['BillingDigital'] = df['BillingDigital'].fillna('Sim')
        df['MetodoPagamento'] = df['MetodoPagamento'].fillna('Cheque Eletrônico')
        
        # Seed first 1000 customers for local DB operations
        count = 0
        for _, row in df.head(1000).iterrows():
            customer_id = f"CS-{row.name + 10000}"
            
            # Simple segmentation
            segment = "Silver"
            if row['idoso'] == 1:
                segment = "New"
            if row['tempoDeServico'] > 50:
                segment = "Loyal"
            if row['FaturaMensal'] > 90:
                segment = "VIP"
            elif row['FaturaMensal'] > 60:
                segment = "Premium"
                
            # Basic health score formulation
            risk = 0.1
            if row['Contrato'] == 'Mensal':
                risk += 0.3
            if row['NumTicketsTecnico'] > 2:
                risk += 0.4
            health_score = max(0.0, min(100.0, (1 - risk) * 100 - row['NumTickets'] * 10))
            
            cursor.execute("""
                INSERT INTO customers (
                    customer_id, genero, idoso, parceiro, dependentes, tempo_de_servico,
                    servico_telefone, multi_linhas, servico_internet, servico_seguranca_cyber,
                    servico_backup, seguro_dispositivos, servico_suporte_tecnico, streaming_tv,
                    streaming_filmes, contrato, billing_digital, metodo_pagamento,
                    fatura_mensal, fatura_total, num_tickets, num_tickets_tecnico, segment, health_score
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                customer_id, row['genero'], int(row['idoso']), row['parceiro'], row['dependentes'], float(row['tempoDeServico']),
                row['ServicoTelefone'], row['MultiLinhas'], row['ServicoInternet'], row['ServicoSegurancaCyber'],
                row['ServicoBackup'], row['SeguroDispositivos'], row['ServicoSuporteTecnico'], row['StreamingTV'],
                row['StreamingFilmes'], row['Contrato'], row['BillingDigital'], row['MetodoPagamento'],
                float(row['FaturaMensal']), float(row['FaturaTotal']), float(row['NumTickets']), float(row['NumTicketsTecnico']),
                segment, health_score
            ))
            count += 1
            
        conn.commit()
        conn.close()
        return count
    except Exception as e:
        print(f"Error seeding database from CSV: {e}")
        conn.close()
        return -1

def add_audit_log(username: str, action: str, details: str = None) -> None:
    """Inserts a new audit log record."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO audit_logs (username, action, details) VALUES (?, ?, ?)", (username, action, details))
    conn.commit()
    conn.close()

def get_audit_logs(limit: int = 100) -> List[Dict[str, Any]]:
    """Fetches list of recent audit logs."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM audit_logs ORDER BY timestamp DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_all_customers() -> List[Dict[str, Any]]:
    """Retrieves all customers from the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM customers")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_customer_by_id(customer_id: str) -> Optional[Dict[str, Any]]:
    """Retrieves a single customer profile by ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM customers WHERE customer_id = ?", (customer_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def search_customers(query: str = '', segment: str = 'All', limit: int = 100) -> List[Dict[str, Any]]:
    """Searches and filters customer profiles in the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    sql = "SELECT * FROM customers WHERE 1=1"
    params = []
    
    if query:
        sql += " AND (customer_id LIKE ? OR metodo_pagamento LIKE ? OR contrato LIKE ?)"
        params.extend([f"%{query}%", f"%{query}%", f"%{query}%"])
        
    if segment != 'All':
        sql += " AND segment = ?"
        params.append(segment)
        
    sql += " LIMIT ?"
    params.append(limit)
    
    cursor.execute(sql, params)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def log_prediction(customer_id: str, churn_prob: float, churn_predicted: int, risk_tier: str, 
                   reason: str, action: str, confidence: float, revenue: float) -> None:
    """Logs model predictions into the predictions history database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    # 1. Log active prediction summary
    cursor.execute("""
        INSERT INTO predictions (customer_id, churn_probability, churn_predicted, risk_tier, 
                                 reason_for_churn, recommended_action, confidence_score, revenue_impact)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (customer_id, churn_prob, churn_predicted, risk_tier, reason, action, confidence, revenue))
    # 2. Log timeline change history
    try:
        cursor.execute("""
            INSERT INTO prediction_history (customer_id, churn_probability)
            VALUES (?, ?)
        """, (customer_id, churn_prob))
    except Exception:
        pass  # prediction_history table may not exist in all DB versions
    conn.commit()
    conn.close()

def get_prediction_history(limit: int = 100) -> List[Dict[str, Any]]:
    """Retrieves list of prediction history linked to customer details."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.*, c.fatura_mensal, c.contrato 
        FROM predictions p 
        LEFT JOIN customers c ON p.customer_id = c.customer_id
        ORDER BY p.prediction_date DESC 
        LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_retention_campaigns() -> List[Dict[str, Any]]:
    """Retrieves list of active retention campaigns."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM retention_campaigns WHERE active = 1")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def add_manager_note(customer_id: str, note: str, username: str) -> None:
    """Inserts a new manager note for a customer."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO customer_notes (customer_id, note, created_by) VALUES (?, ?, ?)", (customer_id, note, username))
    conn.commit()
    conn.close()

def get_manager_notes(customer_id: str) -> List[Dict[str, Any]]:
    """Retrieves all notes logged for a customer."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM customer_notes WHERE customer_id = ? ORDER BY created_at DESC", (customer_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_db_kpis() -> Dict[str, Any]:
    """Calculates corporate database KPIs."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. Total Customers
    cursor.execute("SELECT COUNT(*) FROM customers")
    total_cust = cursor.fetchone()[0]
    
    # 2. Total Monthly Revenue (MRR)
    cursor.execute("SELECT SUM(fatura_mensal) FROM customers")
    mrr = cursor.fetchone()[0] or 0.0
    
    # 3. Average Tenure
    cursor.execute("SELECT AVG(tempo_de_servico) FROM customers")
    avg_tenure = cursor.fetchone()[0] or 0.0
    
    # 4. Inactive / Dormant
    cursor.execute("SELECT COUNT(*) FROM customers WHERE segment = 'Dormant'")
    dormant_count = cursor.fetchone()[0]
    
    conn.close()
    return {
        'total_customers': total_cust,
        'mrr': round(mrr, 2),
        'avg_tenure': round(avg_tenure, 1),
        'dormant_count': dormant_count
    }

