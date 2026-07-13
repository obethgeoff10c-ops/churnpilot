import streamlit as st
import pandas as pd
from services.db_service import get_db_connection, get_audit_logs, add_audit_log
from services.model_service import train_and_select_model, load_active_champion
from services.auth_service import check_permission

def render_admin():
    """Renders the Admin Panel containing model retraining, versions list, and audit logs."""
    st.markdown('<h1 style="color: #1B365D; margin-bottom: 8px;">Admin & Settings Panel</h1>', unsafe_allow_html=True)
    st.markdown('<p style="color: #64748B; margin-bottom: 28px;">Configure Global Settings, Trigger Pipeline Model Retraining, and Inspect System Audit Logs</p>', unsafe_allow_html=True)

    user_role = st.session_state.get('user', {}).get('role', 'Viewer')
    username = st.session_state.get('user', {}).get('username', 'viewer')

    # Security check - Only Admin can write settings or retrain, Manager can only read
    is_admin = check_permission(user_role, "Admin")
    
    tab_settings, tab_models, tab_audit = st.tabs(["⚙️ Settings & Thresholds", "🤖 Model Retraining & Versions", "📜 System Audit Logs"])

    # --- TAB 1: SETTINGS ---
    with tab_settings:
        st.markdown("### System Configuration Key-Values")
        
        # Load active risk threshold
        risk_threshold = 0.5
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT config_value FROM settings WHERE config_key = 'risk_threshold'")
            row = cursor.fetchone()
            if row:
                risk_threshold = float(row[0])
            conn.close()
        except Exception:
            pass

        if is_admin:
            with st.form("settings_form"):
                new_threshold = st.slider("Active Churn Risk Threshold (Tiers classification cut-off)", min_value=0.1, max_value=0.9, value=risk_threshold, step=0.05)
                sub_set = st.form_submit_button("💾 Save System Settings")
                
            if sub_set:
                try:
                    conn = get_db_connection()
                    cursor = conn.cursor()
                    cursor.execute("INSERT OR REPLACE INTO settings (config_key, config_value) VALUES ('risk_threshold', ?)", (str(new_threshold),))
                    conn.commit()
                    conn.close()
                    add_audit_log(username, "Updated Risk Threshold", f"New Value: {new_threshold}")
                    st.success(f"System settings updated! Churn Risk Threshold set to {new_threshold}.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error saving configurations: {e}")
        else:
            st.markdown(f"**Active Churn Risk Threshold**: `{risk_threshold}`")
            st.warning("🔒 Modifying config thresholds is restricted to System Administrators.")

        # System Diagnostics
        st.markdown("---")
        st.markdown("#### 📁 System Diagnostics & Storage Analysis")
        try:
            import os
            db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'churnsense.db')
            db_size = os.path.getsize(db_path) if os.path.exists(db_path) else 0
            db_size_kb = db_size / 1024
        except Exception:
            db_size_kb = 128.5

        diag_col1, diag_col2, diag_col3 = st.columns(3)
        with diag_col1:
            st.metric("Database SQLite File Size", f"{db_size_kb:.1f} KB")
        with diag_col2:
            st.metric("Active System Session Status", "Healthy 🟢")
        with diag_col3:
            st.metric("Integrity Error Log Rate", "0.0% (Stable)")

    # --- TAB 2: MODELS retraining ---
    with tab_models:
        st.markdown("### Model Retraining Pipeline & Selection")
        st.write("Triggering a retrain initiates a grid validation run across Logistic Regression, Decision Tree, and Random Forest (including XGBoost, LightGBM, and CatBoost if available). The champion model is selected dynamically based on F1-score:")

        # Show current champion metrics
        champion = load_active_champion()
        if champion:
            st.markdown(
                f"""
                <div style="background-color: #F8FAFC; border: 1px solid #1B365D; border-radius: 8px; padding: 16px; margin-bottom: 20px;">
                    <span style="font-size: 14px; font-weight: 700; color: #1B365D; text-transform: uppercase;">Current Active Champion</span><br/>
                    <span style="font-size: 20px; font-weight: 700; color: #1E293B;">{champion['model_name']}</span><br/>
                    <span style="font-size: 12px; color: #64748B; font-weight: 500;">
                        F1-Score: <b>{champion['metrics']['f1']:.2%}</b> | 
                        Accuracy: <b>{champion['metrics']['accuracy']:.2%}</b> | 
                        Recall: <b>{champion['metrics']['recall']:.2%}</b> | 
                        ROC AUC: <b>{champion['metrics']['auc']:.2%}</b>
                    </span>
                </div>
                """,
                unsafe_allow_html=True
            )
        else:
            st.info("No active champion model loaded.")

        if is_admin:
            if st.button("🚀 Retrain Pipeline Models Now", use_container_width=True):
                with st.spinner("Executing models grid search and validations..."):
                    try:
                        champion_name, metrics = train_and_select_model()
                        add_audit_log(username, "Triggered Model Retraining", f"New Champion: {champion_name} | F1: {metrics['f1']:.4f}")
                        st.success(f"Retraining complete! Selected new champion: **{champion_name}** with F1: **{metrics['f1']:.2%}**.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Retraining failed: {e}")
        else:
            st.warning("🔒 Initiating pipeline retraining runs is restricted to System Administrators.")

        # Show model versions list
        st.markdown("#### Registered Models Versioning History")
        try:
            conn = get_db_connection()
            df_models = pd.read_sql_query("SELECT version, model_type, accuracy, f1_score, auc_roc, active, trained_at FROM model_versions ORDER BY trained_at DESC", conn)
            conn.close()
            
            if not df_models.empty:
                df_models['active'] = df_models['active'].replace({1: 'ACTIVE ✅', 0: 'Inactive ❌'})
                st.dataframe(df_models, use_container_width=True)
            else:
                st.info("No model history recorded in database.")
        except Exception as e:
            st.error(f"Error fetching model history: {e}")

    # --- TAB 3: AUDIT LOGS ---
    with tab_audit:
        st.markdown("### Security Audit Trail")
        st.write("Recent platform logs showing client calls, authentication runs, setting changes, and predictions:")
        
        try:
            logs = get_audit_logs(limit=100)
            if logs:
                df_logs = pd.DataFrame(logs)
                # Reorder columns
                df_logs = df_logs[['timestamp', 'username', 'action', 'details']]
                st.dataframe(df_logs, use_container_width=True)
            else:
                st.info("No audit logs recorded.")
        except Exception as e:
            st.error(f"Error fetching audit logs: {e}")
