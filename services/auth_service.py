import hashlib
import secrets
import sqlite3
from typing import Optional, Dict, Any
from services.db_service import get_db_connection, add_audit_log

ITERATIONS = 100000
HASH_NAME = 'sha256'

def hash_password(password: str, salt: Optional[str] = None) -> tuple[str, str]:
    """Hashes a password with PBKDF2-SHA256 and returns (hash_hex, salt_hex)."""
    if salt is None:
        salt_bytes = secrets.token_bytes(16)
        salt_hex = salt_bytes.hex()
    else:
        salt_hex = salt
        salt_bytes = bytes.fromhex(salt_hex)
        
    pwd_bytes = password.encode('utf-8')
    pwd_hash = hashlib.pbkdf2_hmac(HASH_NAME, pwd_bytes, salt_bytes, ITERATIONS)
    return pwd_hash.hex(), salt_hex

def verify_password(password: str, salt_hex: str, hash_hex: str) -> bool:
    """Verifies that a password matches a given hash and salt."""
    recalculated_hash, _ = hash_password(password, salt_hex)
    return secrets.compare_digest(recalculated_hash, hash_hex)

def register_user(username: str, password: str, role: str, email: Optional[str] = None) -> bool:
    """Registers a new user in the database."""
    role = role.capitalize()
    if role not in ['Admin', 'Manager', 'Analyst', 'Viewer']:
        return False
        
    pwd_hash, salt = hash_password(password)
    
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (username, password_hash, salt, role, email) VALUES (?, ?, ?, ?, ?)",
            (username, pwd_hash, salt, role, email)
        )
        conn.commit()
        add_audit_log("system", f"User registered: {username}", f"Role: {role}")
        success = True
    except sqlite3.IntegrityError:
        success = False
    finally:
        conn.close()
    return success

def authenticate_user(username: str, password: str) -> Optional[Dict[str, Any]]:
    """Authenticates a user and returns a dict with details if successful."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()
    
    if row is None:
        add_audit_log("system", "Failed authentication", f"Username: {username} (not found)")
        return None
        
    user = dict(row)
    if verify_password(password, user['salt'], user['password_hash']):
        add_audit_log(username, "Successful authentication", f"Role: {user['role']}")
        # Remove sensitive credentials from the returned dictionary
        del user['password_hash']
        del user['salt']
        return user
        
    add_audit_log(username, "Failed authentication", "Incorrect password")
    return None

def seed_default_users() -> int:
    """Seeds default accounts if the users table is currently empty."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM users")
    count = cursor.fetchone()[0]
    if count > 0:
        conn.close()
        return 0 # Already seeded
        
    conn.close()
    
    # Register default credentials
    default_users = [
        ("admin", "admin123", "Admin", "admin@churnsense.ai"),
        ("manager", "manager123", "Manager", "manager@churnsense.ai"),
        ("analyst", "analyst123", "Analyst", "analyst@churnsense.ai"),
        ("viewer", "viewer123", "Viewer", "viewer@churnsense.ai")
    ]
    
    seeded_count = 0
    for username, password, role, email in default_users:
        if register_user(username, password, role, email):
            seeded_count += 1
            
    return seeded_count

def check_permission(user_role: str, required_role: str) -> bool:
    """Helper method to determine role permissions hierarchy.
    
    Roles hierarchy: Admin > Manager > Analyst > Viewer
    """
    role_order = {
        'Admin': 4,
        'Manager': 3,
        'Analyst': 2,
        'Viewer': 1
    }
    
    user_val = role_order.get(user_role.capitalize(), 0)
    req_val = role_order.get(required_role.capitalize(), 0)
    return user_val >= req_val
