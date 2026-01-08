
import tkinter as tk
from tkinter import filedialog
import sys

def test_browse_tk():
    try:
        # Create root but hide it
        root = tk.Tk()
        root.withdraw()
        root.attributes('-topmost', True) # Bring to front
        
        print("Opening Tkinter dialog...")
        path = filedialog.askdirectory()
        
        if path:
            print(f"Selected: {path}")
        else:
            print("Cancelled")
            
        root.destroy()
    except Exception as e:
        print(f"Tkinter failed: {e}")

if __name__ == "__main__":
    test_browse_tk()
