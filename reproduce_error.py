
import os
from PIL import Image
from app.core.analyzer import analyzer

def test_analyzer():
    # Create a dummy image
    img = Image.new('RGB', (100, 100), color = 'red')
    img.save('test_image.jpg')
    
    try:
        print("Analyzing image...")
        result = analyzer.analyze_image('test_image.jpg')
        print(f"Result: {result}")
    except Exception as e:
        print(f"Error during analysis: {e}")
    finally:
        if os.path.exists('test_image.jpg'):
            os.remove('test_image.jpg')

if __name__ == "__main__":
    test_analyzer()
