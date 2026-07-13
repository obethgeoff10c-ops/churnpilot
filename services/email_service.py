from typing import Dict, Any

class EmailService:
    """Generates personalized retention email drafts based on customer profiles and AI recommendations."""
    
    @staticmethod
    def generate_retention_email_draft(customer_dict: Dict[str, Any], recommendation: Dict[str, Any], segment: str) -> str:
        """Composes a targeted email draft."""
        fatura = float(customer_dict.get('FaturaMensal', 0.0))
        contract = customer_dict.get('Contrato', 'Mensal')
        primary_action = recommendation.get('actions', [{}])[0].get('detail', 'a special promotion')
        
        if segment in ["Enterprise", "VIP", "Premium"]:
            subject = "Exclusive VIP Account Review - Action Required"
            greeting = "Dear Valued Executive Client,"
            body = f"""We are writing to personally thank you for your continued partnership. As a {segment} member, you are entitled to priority services.

We have reviewed your account and noticed an opportunity to optimize your {contract} contract (currently ${fatura:.2f}/mo).

We would like to offer you the following exclusive upgrade:
{primary_action}

Your dedicated account manager will be reaching out shortly to schedule a brief consultation.

Warm regards,
Executive Services Team
ChurnSense AI"""
        elif recommendation.get('priority') in ["High", "Critical"]:
            subject = "Special Loyalty Offer Just For You | 20% Discount"
            greeting = "Dear Customer,"
            body = f"""We sincerely value your loyalty. We are checking in to ensure you are completely satisfied with your service.

Because you are currently on a {contract} plan (${fatura:.2f}/mo), we wanted to offer you a special promotion to lower your monthly bill:
{primary_action}

To claim this offer, simply reply to this email or click the link below.

Thank you for choosing us,
Loyalty & Retention Team
ChurnSense AI"""
        else:
            subject = "Share the Love! Earn Rewards with ChurnSense"
            greeting = "Hello,"
            body = f"""We hope you are enjoying your service! 

Did you know you can earn account credits by referring friends and family?
{primary_action}

Thank you for being a great customer.

Best,
Customer Success Team
ChurnSense AI"""

        return f"Subject: {subject}\n\n{greeting}\n\n{body}"
