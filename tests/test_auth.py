# standard assertions only
from services.auth_service import hash_password, verify_password, check_permission

def test_password_hashing():
    # Hash password
    pwd = "secretpassword"
    pwd_hash, salt = hash_password(pwd)
    
    assert pwd_hash is not None
    assert salt is not None
    assert pwd_hash != pwd # Should not be plain text
    
    # Verify correct password
    assert verify_password(pwd, salt, pwd_hash) is True
    
    # Verify incorrect password
    assert verify_password("wrongpassword", salt, pwd_hash) is False

def test_role_hierarchy():
    # Viewer checks
    assert check_permission('Viewer', 'Viewer') is True
    assert check_permission('Viewer', 'Analyst') is False
    assert check_permission('Viewer', 'Manager') is False
    assert check_permission('Viewer', 'Admin') is False
    
    # Analyst checks
    assert check_permission('Analyst', 'Viewer') is True
    assert check_permission('Analyst', 'Analyst') is True
    assert check_permission('Analyst', 'Manager') is False
    
    # Manager checks
    assert check_permission('Manager', 'Viewer') is True
    assert check_permission('Manager', 'Manager') is True
    assert check_permission('Manager', 'Admin') is False
    
    # Admin checks
    assert check_permission('Admin', 'Viewer') is True
    assert check_permission('Admin', 'Admin') is True
