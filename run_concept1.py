#!/usr/bin/env python3
"""Launch the Skyhook Concept 1 simulation (three equal drones)."""

import sys
sys.path.append('/Users/yahelca/Documents')  

from skyhook.gui import Concept1App

if __name__ == "__main__":
    app = Concept1App()
    app.run()
