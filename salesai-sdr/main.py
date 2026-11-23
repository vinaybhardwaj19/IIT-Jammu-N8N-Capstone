"""
SalesAI SDR Entry Point (salesai-sdr wrapper)
==============================================
IIT Jammu Summer School 2026 | Capstone Project | Vinay Bhardwaj
"""

import os
import sys

# Forward all arguments to root main.py
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

if __name__ == "__main__":
    from main import main
    main()
