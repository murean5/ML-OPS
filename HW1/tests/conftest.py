"""Pytest fixtures. Set env vars before app import."""

import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Set temp dirs before any app imports
_tmp = tempfile.mkdtemp()
os.environ.setdefault("MODELS_DIR", os.path.join(_tmp, "models"))
os.environ.setdefault("DATASETS_DIR", os.path.join(_tmp, "data"))
os.makedirs(os.environ["MODELS_DIR"], exist_ok=True)
os.makedirs(os.environ["DATASETS_DIR"], exist_ok=True)

