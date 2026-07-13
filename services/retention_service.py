from typing import Dict, Any, List

def generate_retention_recommendations(customer: Dict[str, Any], churn_prob: float) -> Dict[str, Any]:
    """Generates next-best-action offers based on customer features and churn risk."""
    
    # Standardize field names
    contract = customer.get('Contrato', customer.get('contrato', 'Mensal'))
    monthly_charges = float(customer.get('FaturaMensal', customer.get('fatura_mensal', 0)))
    tenure = float(customer.get('tempoDeServico', customer.get('tempo_de_servico', 0)))
    tech_tickets = float(customer.get('NumTicketsTecnico', customer.get('num_tickets_tecnico', 0)))
    total_tickets = float(customer.get('NumTickets', customer.get('num_tickets', 0)))
    internet = customer.get('ServicoInternet', customer.get('servico_internet', 'Não'))
    security = customer.get('ServicoSegurancaCyber', customer.get('servico_seguranca_cyber', 'Não'))
    backup = customer.get('ServicoBackup', customer.get('servico_backup', 'Não'))
    support = customer.get('ServicoSuporteTecnico', customer.get('servico_suporte_tecnico', 'Não'))

    recommendations = []
    explanation = ""
    
    # 1. Determine priority
    if churn_prob >= 0.7:
        priority = "High"
    elif churn_prob >= 0.3:
        priority = "Medium"
    else:
        priority = "Low"

    # 2. Rules matching
    if contract in ['Mensal', 'Month-to-month'] and churn_prob >= 0.5:
        recommendations.append({
            'action': 'Contract Upgrade Discount',
            'detail': 'Offer a 20% discount on a 1-Year or 2-Year contract renewal.',
            'financial_impact': f"-${monthly_charges * 0.2:.2f}/mo (Locked for 12 mos)",
            'success_rate': '82%'
        })
        explanation += "Customer is currently on a flexible Month-to-Month contract with a high risk score. Converting them to an annual plan reduces immediate churn threat. "

    if tech_tickets >= 1 or total_tickets > 2:
        recommendations.append({
            'action': 'Proactive Tech Support Audit',
            'detail': 'Schedule a free technician call to audit line quality and upgrade active routers/modems.',
            'financial_impact': 'One-time cost $50 (Service cost)',
            'success_rate': '76%'
        })
        explanation += f"Customer has opened {int(total_tickets)} support tickets ({int(tech_tickets)} technical). Support friction is a major churn contributor. "

    if internet != 'Não' and (security == 'Não' or backup == 'Não' or support == 'Não'):
        missing_services = []
        if security == 'Não': missing_services.append("Online Security")
        if backup == 'Não': missing_services.append("Cloud Backup")
        if support == 'Não': missing_services.append("Premium Support")
        
        services_str = ", ".join(missing_services)
        recommendations.append({
            'action': 'Security/Backup Loyalty Bundle',
            'detail': f"Bundle free 3-month trial of {services_str} to add customer value.",
            'financial_impact': 'Free for 3 mos, then +$15/mo upsell potential',
            'success_rate': '68%'
        })
        explanation += f"Customer uses internet but lacks value-added security options ({services_str}). Bundling these increases product hook and customer loyalty. "

    if monthly_charges > 85 and tenure > 24:
        recommendations.append({
            'action': 'VIP Support Upgrades & Rewards',
            'detail': 'Provide free access to VIP premium customer service line and waiver of any late payment fees.',
            'financial_impact': '$0 direct cost, loyalty lock',
            'success_rate': '90%'
        })
        explanation += "Customer is a high-value customer (MRR > $85) with long tenure. Loyal high-value accounts respond extremely well to VIP validation. "

    # Graceful fallback if no rules are met
    if not recommendations:
        recommendations.append({
            'action': 'Routine Account Health Check',
            'detail': 'Send automated loyalty email checking on service satisfaction.',
            'financial_impact': '$0 cost',
            'success_rate': '40%'
        })
        explanation = "No urgent risk factors found. Recommend routine loyalty communications."

    return {
        'priority': priority,
        'actions': recommendations,
        'explanation': explanation.strip()
    }
