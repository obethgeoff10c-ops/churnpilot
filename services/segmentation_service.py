from typing import Dict, Any, List

def classify_customer(customer: Dict[str, Any], churn_prob: float = 0.0) -> tuple[str, List[str]]:
    """Classifies a customer into a primary segment and returns behavioral tags."""
    tags = []
    
    # Extract values safely
    tenure = float(customer.get('tempoDeServico', customer.get('tempo_de_servico', 0)))
    monthly_charges = float(customer.get('FaturaMensal', customer.get('fatura_mensal', 0)))
    tech_tickets = float(customer.get('NumTicketsTecnico', customer.get('num_tickets_tecnico', 0)))
    total_tickets = float(customer.get('NumTickets', customer.get('num_tickets', 0)))
    is_elderly = int(customer.get('idoso', 0)) == 1

    # 1. Primary Segment classification
    if tenure <= 3:
        primary_segment = "New"
    elif monthly_charges > 90 and tenure > 12:
        primary_segment = "VIP"
    elif monthly_charges > 60 and tenure > 12:
        primary_segment = "Premium"
    elif tenure > 48:
        primary_segment = "Loyal"
    elif monthly_charges < 25 and tenure > 6 and total_tickets == 0:
        primary_segment = "Dormant"
    else:
        primary_segment = "Standard"

    # 2. Assign behavioral tags
    if churn_prob >= 0.7:
        tags.append("High Risk")
    elif churn_prob >= 0.4:
        tags.append("Medium Risk")
        
    if monthly_charges > 85:
        tags.append("High Value")
        
    if tenure > 36:
        tags.append("Loyal")
        
    if tech_tickets >= 2 or total_tickets >= 4:
        tags.append("Frequent Complainer")
        
    if is_elderly:
        tags.append("Senior Citizen")
        
    if float(customer.get('FaturaTotal', customer.get('fatura_total', 0))) == 0:
        tags.append("Inactive Billing")

    return primary_segment, tags
