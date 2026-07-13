import sqlite3
import os
import pandas as pd
from typing import List, Dict, Any, Optional
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'churnsense.db')
SCHEMA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'schema.sql')

def get_db_connection() -> sqlite3.Connection:
    """Returns a SQLite connection object with dict row factory."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db() -> None:
    """Loads and executes the schema.sql script to setup relational tables and indexes."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if os.path.exists(SCHEMA_PATH):
        with open(SCHEMA_PATH, 'r', encoding='utf-8') as f:
            schema_sql = f.read()
        try:
            cursor.executescript(schema_sql)
            conn.commit()
        except Exception as e:
            print(f"Error running database schema SQL: {e}")
            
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

    # Default Segments configuration
    default_segments = [
        ("VIP", "High MRR and long tenure accounts", 12.0, 90.0),
        ("Premium", "Standard subscription with premium features", 12.0, 60.0),
        ("Loyal", "Long term subscribers", 48.0, 0.0),
        ("Dormant", "Low billing accounts with inactive tickets", 6.0, 0.0),
        ("New", "Subscriber accounts created recently", 0.0, 0.0)
    ]
    for name, desc, min_t, min_c in default_segments:
        cursor.execute("INSERT OR IGNORE INTO customer_segments (name, description, criteria_min_tenure, criteria_min_charges) VALUES (?, ?, ?, ?)", 
                       (name, desc, min_t, min_c))

    conn.commit()
    conn.close()

def seed_customers_from_csv(csv_path: str) -> int:
    """Seeds the customers table with records from the CSV file if table is empty."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM customers")
    if cursor.fetchone()[0] > 0:
        conn.close()
        return 0 # Already seeded
        
    if not os.path.exists(csv_path):
        conn.close()
        return -1
        
    try:
        df = pd.read_csv(csv_path, sep=';')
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
        
        for col in ['ServicoInternet', 'ServicoSegurancaCyber', 'ServicoBackup', 'SeguroDispositivos', 'ServicoSuporteTecnico', 'StreamingTV', 'StreamingFilmes']:
            df[col] = df[col].fillna('Não')
            df[col] = df[col].replace('Sem serviço de internet', 'Não')
            df[col] = df[col].replace('Sem serviço de telefone', 'Não')
            
        df['Contrato'] = df['Contrato'].fillna('Mensal')
        df['BillingDigital'] = df['BillingDigital'].fillna('Sim')
        df['MetodoPagamento'] = df['MetodoPagamento'].fillna('Cheque Eletrônico')
        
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
            
            # Seed Billing log for context
            due_date = datetime.now()
            cursor.execute("""
                INSERT INTO billing (customer_id, amount, payment_status, due_date, paid_date)
                VALUES (?, ?, 'Paid', ?, ?)
            """, (customer_id, float(row['FaturaMensal']), due_date.strftime('%Y-%m-%d'), due_date.strftime('%Y-%m-%d')))
            
            count += 1
            
        conn.commit()
        conn.close()
        return count
    except Exception as e:
        print(f"Error seeding database: {e}")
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
    cursor.execute("""
        INSERT INTO prediction_history (customer_id, churn_probability)
        VALUES (?, ?)
    """, (customer_id, churn_prob))
    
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
    """Inserts a new customer note for a customer profile (replaces manager_notes)."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO customer_notes (customer_id, note, created_by) VALUES (?, ?, ?)", (customer_id, note, username))
    conn.commit()
    conn.close()

def get_manager_notes(customer_id: str) -> List[Dict[str, Any]]:
    """Retrieves all notes logged for a customer profile."""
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
