import sys
import traceback

try:
    import app.main
    print("Success loading main.")
except Exception as e:
    traceback.print_exc()

try:
    import tests.test_panchang
    print("Success loading tests.")
except Exception as e:
    traceback.print_exc()
