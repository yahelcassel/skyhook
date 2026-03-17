#!/usr/bin/env python3
"""Launch the Skyhook Concept 2 simulation (central lifter + 3 stabilisers)."""

import sys
sys.path.append('/Users/yahelca/Documents')

from skyhook.gui import Concept2App

if __name__ == "__main__":
    app = Concept2App()
    app.run()
