import pandas as pd
import os
from typing import Dict, Any, Tuple

class UploadService:
    """Validates batch upload files (CSV/Excel) before processing."""
    
    REQUIRED_COLUMNS = [
        'customer_id', 'genero', 'idoso', 'parceiro', 'dependentes', 'tempoDeServico',
        'ServicoTelefone', 'MultiLinhas', 'ServicoInternet', 'ServicoSegurancaCyber',
        'ServicoBackup', 'SeguroDispositivos', 'ServicoSuporteTecnico', 'StreamingTV',
        'StreamingFilmes', 'Contrato', 'BillingDigital', 'MetodoPagamento',
        'FaturaMensal', 'FaturaTotal'
    ]

    @staticmethod
    def validate_batch_file(file_path: str) -> Dict[str, Any]:
        """Validates the structure and data types of an uploaded batch file."""
        if not os.path.exists(file_path):
            return {"is_valid": False, "errors": ["File does not exist."], "record_count": 0}
            
        ext = os.path.splitext(file_path)[1].lower()
        try:
            if ext == '.csv':
                # Try reading with different separators
                try:
                    df = pd.read_csv(file_path, sep=';')
                    if len(df.columns) < 10:
                        df = pd.read_csv(file_path, sep=',')
                except:
                    df = pd.read_csv(file_path, sep=',')
            elif ext in ['.xls', '.xlsx']:
                df = pd.read_excel(file_path)
            else:
                return {"is_valid": False, "errors": [f"Unsupported file extension '{ext}'."], "record_count": 0}
                
            errors = []
            
            # 1. Check required columns
            missing_cols = [col for col in UploadService.REQUIRED_COLUMNS if col not in df.columns]
            if missing_cols:
                errors.append(f"Missing required columns: {', '.join(missing_cols)}")
                
            # 2. Check for empty file
            if df.empty:
                errors.append("Uploaded file contains no records.")
                
            # 3. Check for exact duplicate rows
            duplicates = df.duplicated().sum()
            if duplicates > 0:
                errors.append(f"Found {duplicates} completely duplicated rows (will be dropped during processing).")
                
            # 4. Check for invalid data types (e.g., FaturaMensal should be numeric)
            if 'FaturaMensal' in df.columns:
                non_numeric = pd.to_numeric(df['FaturaMensal'], errors='coerce').isna().sum()
                if non_numeric > 0:
                    errors.append(f"Found {non_numeric} rows with non-numeric values in 'FaturaMensal'.")
                    
            is_valid = len([e for e in errors if not e.startswith("Found")]) == 0 # Only fail on structural errors
            
            return {
                "is_valid": is_valid,
                "errors": errors,
                "record_count": len(df),
                "dataframe": df if is_valid else None
            }
            
        except Exception as e:
            return {"is_valid": False, "errors": [f"File parsing error: {str(e)}"], "record_count": 0}
