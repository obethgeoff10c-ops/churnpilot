import sqlite3
from typing import List, Dict, Any, Optional
from services.database_service import get_db_connection, get_customer_by_id
from datetime import datetime, timedelta

class CustomerService:
    """Manages customer operational records, billing history, complaints logs, and milestones timeline."""
    
    @staticmethod
    def get_profile(customer_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves a single customer profile metadata by ID."""
        return get_customer_by_id(customer_id)

    @staticmethod
    def get_billing_history(customer_id: str) -> List[Dict[str, Any]]:
        """Retrieves billing invoice histories for a customer."""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM billing WHERE customer_id = ? ORDER BY due_date DESC", (customer_id,))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"Error fetching billing history: {e}")
            return []
        finally:
            conn.close()

    @staticmethod
    def get_complaints(customer_id: str) -> List[Dict[str, Any]]:
        """Retrieves technical or billing complaint files logged for a customer."""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM customer_complaints WHERE customer_id = ? ORDER BY opened_at DESC", (customer_id,))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"Error fetching complaints: {e}")
            return []
        finally:
            conn.close()

    @staticmethod
    def get_timeline(customer_id: str) -> List[Dict[str, Any]]:
        """Generates a complete chronological timeline for a customer account.
        
        Milestones:
            - Account Activation (Joined date)
            - Billing setup configuration
            - Subscribed contract terms
            - Billing history payments
            - Customer support complaints
            - Model prediction risk events
            - Manager outreach outcomes
        """
        cust = get_customer_by_id(customer_id)
        if not cust:
            return []
            
        timeline_events = []
        
        # 1. Join Date (Signup)
        tenure_months = int(cust['tempo_de_servico'])
        join_date = datetime.now() - timedelta(days=30 * tenure_months)
        timeline_events.append({
            'date': join_date.strftime('%Y-%m-%d %H:%M:%S'),
            'type': 'Created',
            'title': 'Account Created',
            'details': f"Subscriber account activated. Standard profile segment set to: {cust['segment'].upper()}."
        })
        
        # 2. Plan contract confirmation
        plan_date = join_date + timedelta(days=1)
        timeline_events.append({
            'date': plan_date.strftime('%Y-%m-%d %H:%M:%S'),
            'type': 'Plan Change',
            'title': f"Subscribed to {cust['contrato']} Plan",
            'details': f"Monthly billed value: ${cust['fatura_mensal']:.2f}/mo. Payment setup: {cust['metodo_pagamento']}."
        })

        # 3. Fetch Billing history
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT * FROM billing WHERE customer_id = ? ORDER BY paid_date ASC", (customer_id,))
            bills = cursor.fetchall()
            for bill in bills:
                timeline_events.append({
                    'date': f"{bill['paid_date']} 00:00:00" if bill['paid_date'] else f"{bill['due_date']} 00:00:00",
                    'type': 'Payment',
                    'title': f"Invoice payment of ${bill['amount']:.2f}",
                    'details': f"Payment status: {bill['payment_status']}. Invoice settled successfully."
                })
        except Exception:
            pass

        # 4. Fetch Support Complaints
        try:
            cursor.execute("SELECT * FROM customer_complaints WHERE customer_id = ? ORDER BY opened_at ASC", (customer_id,))
            complaints = cursor.fetchall()
            for comp in complaints:
                timeline_events.append({
                    'date': comp['opened_at'],
                    'type': 'Complaint',
                    'title': f"Support ticket opened: {comp['category']}",
                    'details': f"Complaint notes: {comp['description']}. Status: {comp['status']}."
                })
        except Exception:
            pass
            
        # 5. Fetch Predictions History
        try:
            cursor.execute("SELECT * FROM predictions WHERE customer_id = ? ORDER BY prediction_date ASC", (customer_id,))
            preds = cursor.fetchall()
            for pred in preds:
                timeline_events.append({
                    'date': pred['prediction_date'],
                    'type': 'Prediction',
                    'title': f"Risk Assessment Run: {pred['risk_tier']}",
                    'details': f"Churn probability calculated at {pred['churn_probability']:.1%}. Suggested Offer: {pred['recommended_action']}."
                })
        except Exception:
            pass

        # 6. Fetch Manager Notes
        try:
            cursor.execute("SELECT * FROM customer_notes WHERE customer_id = ? ORDER BY created_at ASC", (customer_id,))
            notes = cursor.fetchall()
            for note in notes:
                timeline_events.append({
                    'date': note['created_at'],
                    'type': 'Outreach',
                    'title': f"Outreach action by {note['created_by'].upper()}",
                    'details': note['note']
                })
        except Exception:
            pass
            
        conn.close()
        
        # Sort all timeline milestones in descending chronological order
        return sorted(timeline_events, key=lambda x: x['date'], reverse=True)
