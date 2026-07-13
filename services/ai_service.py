import time
from typing import Dict, Any
from services.analytics_service import AnalyticsService
from services.customer_service import CustomerService
from services.recommendation_service import RecommendationService

class AIService:
    """Powers the AI Business Advisor, integrating NLP intents with live SQLite metrics."""
    
    @staticmethod
    def query_business_advisor(question: str) -> str:
        """Parses a user question and generates a data-backed response."""
        q_lower = question.lower()
        time.sleep(1.2) # Simulate LLM thinking time
        
        # Intent: High-level Revenue & MRR
        if any(kw in q_lower for kw in ['mrr', 'arr', 'revenue', 'money', 'financial']):
            kpis = AnalyticsService.calculate_business_kpis()
            return (f"Based on current live data, our **Monthly Recurring Revenue (MRR)** is **${kpis.get('mrr', 0):,.2f}**, "
                    f"projecting an **ARR** of **${kpis.get('arr', 0):,.2f}**. "
                    f"Currently, we have **${kpis.get('revenue_at_risk', 0):,.2f}** in revenue classified as 'High Risk' due to potential churn.")
                    
        # Intent: Churn & Retention Metrics
        elif any(kw in q_lower for kw in ['churn', 'retention', 'risk rate', 'leaving']):
            kpis = AnalyticsService.calculate_business_kpis()
            churn_pct = kpis.get('churn_rate', 0) * 100
            retention_pct = kpis.get('retention_rate', 0) * 100
            return (f"Our current **estimated churn rate is {churn_pct:.1f}%**, giving us a **retention rate of {retention_pct:.1f}%**. "
                    f"To improve this, I recommend running the '20% Annual Contract Discount' campaign for our standard month-to-month users, "
                    f"which historical data shows provides a 65% lift in retention.")
                    
        # Intent: Customer Profiles / Segments
        elif any(kw in q_lower for kw in ['segment', 'tier', 'distribution', 'customers']):
            segments = AnalyticsService.get_segment_distribution()
            kpis = AnalyticsService.calculate_business_kpis()
            total = kpis.get('total_customers', 1)
            
            response = f"We currently have **{total} total customers**.\n\nHere is the breakdown by segment:\n"
            for seg in segments:
                response += f"- **{seg['segment']}**: {seg['count']} users (Generating ${seg['total_revenue']:,.2f}/mo)\n"
            return response
            
        # Intent: Customer Specific Query (Regex/Keyword fallback for demo)
        elif 'customer' in q_lower and any(char.isdigit() for char in q_lower):
            # Try to extract an ID simply (mock logic for demo)
            words = q_lower.split()
            cust_id = None
            for w in words:
                if w.isdigit():
                    cust_id = w
                    break
            if cust_id:
                return f"Let me pull up the profile for Customer {cust_id}. Based on their history, I recommend checking their recent predictions on the Dashboard and assigning an account manager if they are in the Enterprise tier."
        
        # Intent: Actionable Advice
        elif any(kw in q_lower for kw in ['recommend', 'action', 'what should i do', 'help']):
            return ("To immediately reduce churn, I recommend the following actions:\n"
                    "1. **Enterprise Accounts**: Schedule 1-on-1 executive reviews for any VIP account with > 60% churn probability.\n"
                    "2. **Month-to-Month Users**: Deploy the automated 'Free OTT Subscription' email campaign via the Retention tab.\n"
                    "3. **Data**: Upload the latest Q3 billing CSV to refresh our ML model's accuracy.")
                    
        # Fallback / General Chat
        else:
            return ("I am your ChurnSense AI Copilot. I can answer questions about our live business metrics, revenue (MRR/ARR), churn risks, customer segments, and recommend retention strategies. How can I help you today?")
