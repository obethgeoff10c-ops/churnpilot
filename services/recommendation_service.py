from typing import Dict, Any, List

class RecommendationService:
    """Generates intelligent, segment-aware retention campaigns and next best actions."""
    
    @staticmethod
    def generate_smart_retention_campaign(customer_dict: Dict[str, Any], churn_prob: float, segment: str) -> Dict[str, Any]:
        """Generates personalized retention recommendations based on risk and customer segment."""
        actions = []
        explanation = ""
        priority = "Low"
        
        # Base logic on segment tier
        if segment in ["Enterprise", "VIP", "Premium"]:
            if churn_prob > 0.6:
                priority = "Critical"
                explanation = f"High-value {segment} customer at severe risk of churn. Immediate executive intervention required."
                actions.append({
                    "action": "Assign Executive Account Manager",
                    "detail": "Schedule a 1-on-1 business consultation call with a dedicated executive account manager.",
                    "financial_impact": "High cost, but saves high MRR.",
                    "success_rate": "85% lift"
                })
                actions.append({
                    "action": "Priority SLA & Custom Pricing",
                    "detail": "Offer a custom negotiated pricing plan and upgrade their SLA to priority support.",
                    "financial_impact": "15% revenue discount.",
                    "success_rate": "72% lift"
                })
            elif churn_prob > 0.3:
                priority = "Medium"
                explanation = f"{segment} customer showing early signs of dissatisfaction."
                actions.append({
                    "action": "Exclusive Rewards Program",
                    "detail": "Enroll in the exclusive loyalty rewards program and send a thank-you gift.",
                    "financial_impact": "Low cost.",
                    "success_rate": "40% lift"
                })
                
        else: # Standard, Gold, Silver, Dormant, New, High Risk
            if churn_prob > 0.7:
                priority = "High"
                explanation = "Standard customer with high likelihood of cancellation, likely due to pricing or support friction."
                
                contract = customer_dict.get('Contrato', 'Mensal')
                if contract in ['Mensal', 'Month-to-month']:
                    actions.append({
                        "action": "20% Annual Contract Discount",
                        "detail": "Offer a 20% discount if they switch to a 1-Year or 2-Year contract.",
                        "financial_impact": "20% revenue discount, locks in MRR.",
                        "success_rate": "65% lift"
                    })
                
                actions.append({
                    "action": "Free OTT Subscription",
                    "detail": "Include a free 6-month streaming bundle (TV/Movies) to increase platform stickiness.",
                    "financial_impact": "$10/mo cost.",
                    "success_rate": "55% lift"
                })
            elif churn_prob > 0.4:
                priority = "Medium"
                explanation = "Moderate churn risk detected. Proactive outreach recommended."
                actions.append({
                    "action": "Proactive Support Check-in",
                    "detail": "Send an automated email checking on their service satisfaction.",
                    "financial_impact": "Zero cost.",
                    "success_rate": "25% lift"
                })
            else:
                priority = "Low"
                explanation = "Customer is currently stable and loyal."
                actions.append({
                    "action": "Referral Bonus Campaign",
                    "detail": "Offer a $50 credit for referring a new customer.",
                    "financial_impact": "Positive ROI on acquisition.",
                    "success_rate": "15% lift"
                })
                
        # Fallback if no actions generated
        if not actions:
            actions.append({
                "action": "Monitor Account",
                "detail": "No immediate action required. Continue monitoring usage trends.",
                "financial_impact": "None.",
                "success_rate": "N/A"
            })
            
        return {
            "priority": priority,
            "explanation": explanation,
            "actions": actions
        }
