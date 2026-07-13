# standard assertions only
import os
import pandas as pd
import numpy as np
from services.model_service import ChurnPreprocessor, load_active_champion

def test_preprocessor_pipeline():
    # Construct a sample df with missing values and outliers
    df = pd.DataFrame([{
        'genero': None,
        'idoso': 0.0,
        'parceiro': 'Sim',
        'dependentes': None,
        'tempoDeServico': -24.0, # Negative outlier
        'ServicoTelefone': 'Sim',
        'MultiLinhas': None,
        'ServicoInternet': 'Fibra óptica',
        'ServicoSegurancaCyber': 'Sem serviço de internet', # Outlier
        'ServicoBackup': 'Não',
        'SeguroDispositivos': 'Não',
        'ServicoSuporteTecnico': 'Não',
        'StreamingTV': 'Não',
        'StreamingFilmes': 'Não',
        'Contrato': 'Mensal',
        'BillingDigital': 'Sim',
        'MetodoPagamento': 'Cheque Eletrônico',
        'FaturaMensal': -80.0, # Negative outlier
        'FaturaTotal': None, # Missing value
        'NumTickets': None,
        'NumTicketsTecnico': None
    }])
    
    preprocessor = ChurnPreprocessor()
    preprocessor.fit(df)
    
    # Check imputation values
    assert preprocessor.imputation_values['tempoDeServico'] == 24.0
    assert preprocessor.imputation_values['FaturaMensal'] == 80.0
    
    # Process
    X = preprocessor.transform(df)
    
    # Verify shape
    # 3 scaled numeric fields (tempoDeServico, FaturaMensal, FaturaTotal) + categorical dimensions + 2 tickets support columns
    assert X.shape[0] == 1
    assert X.shape[1] > 10

def test_model_loading_and_inference():
    # Load model
    payload = load_active_champion()
    assert payload is not None
    
    model = payload['model']
    preprocessor = payload['preprocessor']
    model_name = payload['model_name']
    
    assert model is not None
    assert preprocessor is not None
    assert isinstance(model_name, str)
    
    # Test dictionary inference
    customer_sample = {
        'genero': 'Feminino',
        'idoso': 0,
        'parceiro': 'Sim',
        'dependentes': 'Não',
        'tempoDeServico': 12.0,
        'ServicoTelefone': 'Sim',
        'MultiLinhas': 'Sim',
        'ServicoInternet': 'Fibra óptica',
        'ServicoSegurancaCyber': 'Sim',
        'ServicoBackup': 'Não',
        'SeguroDispositivos': 'Não',
        'ServicoSuporteTecnico': 'Não',
        'StreamingTV': 'Não',
        'StreamingFilmes': 'Não',
        'Contrato': 'Mensal',
        'BillingDigital': 'Sim',
        'MetodoPagamento': 'Cheque Eletrônico',
        'FaturaMensal': 85.0,
        'FaturaTotal': 1020.0,
        'NumTickets': 1.0,
        'NumTicketsTecnico': 0.0
    }
    
    X_encoded = preprocessor.transform_dict(customer_sample)
    prob = model.predict_proba(X_encoded)[0][1]
    
    assert 0.0 <= prob <= 1.0
