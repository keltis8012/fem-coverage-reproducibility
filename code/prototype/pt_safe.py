"""Run a Python script with oversized environment variables removed.

WorkBuddy injects ACC_PRODUCT_CONFIG_V3 (~354 KB), which can crash native
extensions such as torch.  Usage:
    python pt_safe.py <script.py> [args...]
"""
import os
import subprocess
import sys

env = {k: v for k, v in os.environ.items() if len(v) <= 128 * 1024}
raise SystemExit(subprocess.call([sys.executable] + sys.argv[1:], env=env))
