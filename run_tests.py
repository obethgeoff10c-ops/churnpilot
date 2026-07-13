import sys
from tests.test_auth import test_password_hashing, test_role_hierarchy
from tests.test_ml import test_preprocessor_pipeline, test_model_loading_and_inference

def run():
    print("==================================================")
    print("CHURNSENSE AI — RUNNING UNIT TESTS")
    print("==================================================")
    
    passed = 0
    failed = 0
    
    # Test List
    tests = [
        ("test_password_hashing", test_password_hashing),
        ("test_role_hierarchy", test_role_hierarchy),
        ("test_preprocessor_pipeline", test_preprocessor_pipeline),
        ("test_model_loading_and_inference", test_model_loading_and_inference)
    ]
    
    for name, func in tests:
        try:
            func()
            print(f"✓ {name}: PASSED")
            passed += 1
        except Exception as e:
            print(f"✗ {name}: FAILED | Error: {e}")
            failed += 1
            
    print("==================================================")
    print(f"SUMMARY: {passed} passed, {failed} failed")
    print("==================================================")
    
    if failed > 0:
        sys.exit(1)
    else:
        sys.exit(0)

if __name__ == '__main__':
    run()
