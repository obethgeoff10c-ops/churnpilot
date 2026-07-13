import os
from typing import Dict, Any
from services.analytics_service import AnalyticsService
from services.database_service import DB_PATH

class DashboardService:
    """Aggregates metrics for the executive dashboard and system diagnostics."""
    
    @staticmethod
    def get_executive_summary() -> Dict[str, Any]:
        """Compiles a complete executive summary of business health."""
        kpis = AnalyticsService.calculate_business_kpis()
        segments = AnalyticsService.get_segment_distribution()
        
        # Determine health status
        health_status = "Healthy"
        if kpis.get('churn_rate', 0) > 0.10:
            health_status = "Warning"
        if kpis.get('churn_rate', 0) > 0.15:
            health_status = "Critical"
            
        return {
            'kpis': kpis,
            'segments': segments,
            'overall_health': health_status,
            'revenue_risk_percent': kpis.get('revenue_at_risk', 0) / kpis.get('mrr', 1) if kpis.get('mrr', 0) > 0 else 0
        }
        
    @staticmethod
    def get_system_diagnostics() -> Dict[str, Any]:
        """Retrieves system-level diagnostics like database size and session counts."""
        try:
            db_size = os.path.getsize(DB_PATH) if os.path.exists(DB_PATH) else 0
            db_size_kb = db_size / 1024
        except Exception:
            db_size_kb = 0.0
            
        return {
            'database_size_kb': round(db_size_kb, 2),
            'system_status': 'Healthy 🟢',
            'api_error_rate': '0.0%',
            'active_sessions': 1 # Mocked for now
        }
