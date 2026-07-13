import numpy as np
import pandas as pd
from typing import Dict, Any, List, Optional, Tuple
from services.model_service import load_active_champion
from services.database_service import log_prediction, add_audit_log

class PredictionService:
    """Manages single and batch customer churn predictions, probabilities, and confidence scores."""
    
    @staticmethod
    def predict_single(customer_dict: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Predicts churn risk and calculates business metrics for a single customer.
        
        Inputs:
            customer_dict: Dictionary containing subscriber features.
            
        Outputs:
            A dictionary containing prediction, probability, risk_tier, health_score, 
            revenue_impact, and confidence_score. None if model is missing.
        """
        payload = load_active_champion()
        if not payload:
            return None
            
        model = payload['model']
        preprocessor = payload['preprocessor']
        
        # Safe total charges calculation
        fatura_mensal = float(customer_dict.get('FaturaMensal', 0.0))
        tenure = float(customer_dict.get('tempoDeServico', 1.0))
        if customer_dict.get('FaturaTotal') is None:
            customer_dict['FaturaTotal'] = fatura_mensal * tenure
            
        try:
            # Execute inference
            X_encoded = preprocessor.transform_dict(customer_dict)
            prob = float(model.predict_proba(X_encoded)[0][1])
            pred = int(model.predict(X_encoded)[0])
        except Exception as e:
            print(f"Prediction inference error: {e}")
            raise e

        # Determine Churn Confidence Score
        # High confidence for extreme bounds (extremely likely or unlikely to churn)
        # Low confidence when near the active classification threshold boundary
        if prob >= 0.85 or prob <= 0.15:
            confidence = 0.92
            confidence_tier = "High"
        elif 0.35 <= prob <= 0.65:
            confidence = 0.58
            confidence_tier = "Low"
        else:
            confidence = 0.78
            confidence_tier = "Medium"
            
        # Determine Health Score (0-100)
        # Penalty increases with tickets, Month-to-month contracts, and high prediction risk
        contract = customer_dict.get('Contrato', 'Mensal')
        tickets = float(customer_dict.get('NumTickets', 0.0))
        tech_tickets = float(customer_dict.get('NumTicketsTecnico', 0.0))
        
        contract_penalty = 15.0 if contract in ['Mensal', 'Month-to-month'] else 0.0
        ticket_penalty = (tickets * 8.0) + (tech_tickets * 12.0)
        risk_penalty = prob * 50.0
        
        health_score = max(0.0, min(100.0, 100.0 - contract_penalty - ticket_penalty - risk_penalty))

        # Risk Classification Tiers
        # High risk threshold default cut-off = 0.5
        if prob >= 0.7:
            risk_tier = "High Risk"
        elif prob >= 0.30:
            risk_tier = "Medium Risk"
        else:
            risk_tier = "Low Risk"
            
        revenue_impact = fatura_mensal if risk_tier == "High Risk" else 0.0
        
        return {
            'churn_probability': prob,
            'churn_predicted': pred,
            'risk_tier': risk_tier,
            'health_score': round(health_score, 1),
            'confidence': confidence,
            'confidence_tier': confidence_tier,
            'revenue_impact': revenue_impact
        }
        
    @staticmethod
    def predict_batch(df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Processes churn predictions across a batch DataFrame."""
        payload = load_active_champion()
        if not payload or df.empty:
            return []
            
        model = payload['model']
        preprocessor = payload['preprocessor']
        
        # Verify inputs and transform
        df_copy = df.copy()
        X_encoded = preprocessor.transform(df_copy)
        
        probabilities = model.predict_proba(X_encoded)[:, 1]
        predictions = model.predict(X_encoded)
        
        results = []
        for idx, row in df_copy.iterrows():
            prob = float(probabilities[idx])
            pred = int(predictions[idx])
            
            # Simple health formula for vector row
            contract = row.get('Contrato', 'Mensal')
            tickets = float(row.get('NumTickets', 0.0))
            tech_tickets = float(row.get('NumTicketsTecnico', 0.0))
            
            contract_penalty = 15.0 if contract in ['Mensal', 'Month-to-month'] else 0.0
            ticket_penalty = (tickets * 8.0) + (tech_tickets * 12.0)
            health = max(0.0, min(100.0, 100.0 - contract_penalty - ticket_penalty - (prob * 50.0)))
            
            risk_tier = "High Risk" if prob >= 0.7 else "Medium Risk" if prob >= 0.3 else "Low Risk"
            
            results.append({
                'row_index': idx,
                'customer_id': row.get('customer_id', f"CS-BATCH-{idx}"),
                'churn_probability': prob,
                'churn_predicted': pred,
                'risk_tier': risk_tier,
                'health_score': round(health, 1),
                'fatura_mensal': float(row.get('FaturaMensal', 0.0))
            })
            
        return results
