#!/usr/bin/env python
"""
Quick train script for improved models
Run this to generate better trained models
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from train_improved_model import main

if __name__ == '__main__':
    main()
