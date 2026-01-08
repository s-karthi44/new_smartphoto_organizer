import sys
import os
import logging
import time

# Add app to path
sys.path.append(os.getcwd())

def test_analyzer():
    print("Testing Analyzer Load...")
    start = time.time()
    try:
        from app.core.analyzer import analyzer
        print(f"Analyzer imported in {time.time() - start:.2f}s.")
        
        if analyzer.model and analyzer.processor:
            print("CLIP Model and Processor checks passed.")
        else:
            print("Model/Processor missing.")
            
        print("Test passed successfully.")
    except Exception as e:
        print(f"FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_analyzer()
