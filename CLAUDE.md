# ChurnSense AI — Engineering Guidelines

This file outlines commands and engineering rules for the ChurnSense AI Platform.

## Execution & Execution Commands

### Streamlit Web App
To start the commercial web application locally:
```bash
streamlit run app.py
```

### FastAPI Service
To launch the REST API server:
```bash
uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
```

### Automated Tests
To run unit and integration tests:
```bash
pytest
```
To run a specific test suite:
```bash
pytest tests/test_auth.py
```

---

## Code Quality & Architecture Style Rules

- **Type Hints**: All function arguments and return types must be fully annotated.
- **Docstrings**: Document classes and methods following Google Python style.
- **Clean Imputations**: Imputation logic must calculate values from the training distribution; hardcoding metrics is strictly forbidden.
- **Strict Scaling**: Always fit the scalar *only* on the training split, and use `.transform()` on testing and validation splits to prevent data leakage.
- **Modularity**: Code should be decoupled into separate packages (e.g. `services`, `utils`, `components`, `pages`).
- **Dependencies & Fallbacks**: If external libraries (like `catboost` or `shap`) fail to load or compile, write robust check statements that fallback to built-in alternatives (`scikit-learn` models and coefficients/feature_importances_) without throwing runtime errors.
- **Role Permissions**: Restrict write features (like editing campaigns or deleting client logs) to Managers and Admins. Viewers must remain read-only.
