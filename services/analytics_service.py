import pandas as pd
from typing import Dict, Any, List
from services.database_service import get_db_connection

class AnalyticsService:
    """Computes advanced business intelligence KPIs and analytics metrics."""
    
    @staticmethod
    def calculate_business_kpis() -> Dict[str, Any]:
        """Calculates core business KPIs including MRR, ARR, LTV, and Churn Rate."""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            # Current MRR
            cursor.execute("SELECT SUM(fatura_mensal) FROM customers")
            mrr = cursor.fetchone()[0] or 0.0
            arr = mrr * 12
            
            # Total Customers
            cursor.execute("SELECT COUNT(*) FROM customers")
            total_customers = cursor.fetchone()[0] or 1
            
            # Average Revenue Per User (ARPU)
            arpu = mrr / total_customers if total_customers > 0 else 0.0
            
            # Revenue at Risk (High Risk customers)
            cursor.execute("""
                SELECT SUM(c.fatura_mensal) 
                FROM predictions p
                JOIN customers c ON p.customer_id = c.customer_id
                WHERE p.risk_tier = 'High Risk' AND p.id IN (
                    SELECT MAX(id) FROM predictions GROUP BY customer_id
                )
            """)
            revenue_at_risk = cursor.fetchone()[0] or 0.0
            
            # Churn Rate (Mocked based on risk distribution for demonstration)
            cursor.execute("""
                SELECT COUNT(DISTINCT customer_id) FROM predictions WHERE risk_tier = 'High Risk'
            """)
            high_risk_count = cursor.fetchone()[0] or 0
            churn_rate = (high_risk_count / total_customers) * 0.15 # estimated actual churn
            retention_rate = 1.0 - churn_rate
            
            # Customer Lifetime Value (LTV) - Simplified: ARPU / Churn Rate
            ltv = arpu / churn_rate if churn_rate > 0 else arpu * 36
            
            # Customer Acquisition Cost (CAC) - Estimated as 1/3 of LTV for SaaS benchmark
            cac = ltv * 0.33
            
            return {
                'mrr': round(mrr, 2),
                'arr': round(arr, 2),
                'arpu': round(arpu, 2),
                'revenue_at_risk': round(revenue_at_risk, 2),
                'churn_rate': round(churn_rate, 4),
                'retention_rate': round(retention_rate, 4),
                'ltv': round(ltv, 2),
                'cac': round(cac, 2),
                'total_customers': total_customers
            }
        except Exception as e:
            print(f"Error calculating KPIs: {e}")
            return {}
        finally:
            conn.close()

    @staticmethod
    def get_segment_distribution() -> List[Dict[str, Any]]:
        """Retrieves customer counts distributed by segmentation tier."""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT segment, COUNT(*) as count, SUM(fatura_mensal) as total_revenue FROM customers GROUP BY segment ORDER BY total_revenue DESC")
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except Exception as e:
            print(f"Error fetching segment distribution: {e}")
            return []
        finally:
            conn.close()
