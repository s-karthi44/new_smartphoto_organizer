
import sys
import os

print("Python executable:", sys.executable)
print("Python version:", sys.version)

try:
    print("Importing app.core.scanner...")
    from app.core import scanner
    print("Success.")
except Exception as e:
    print(f"Error importing scanner: {e}")

try:
    print("Importing app.core.analyzer...")
    from app.core import analyzer
    print("Success.")
except Exception as e:
    print(f"Error importing analyzer: {e}")

try:
    print("Importing app.core.organizer...")
    from app.core import organizer
    print("Success.")
except Exception as e:
    print(f"Error importing organizer: {e}")

try:
    print("Importing app.core.database...")
    from app.core import database
    print("Success.")
except Exception as e:
    print(f"Error importing database: {e}")

print("All imports tested.")
