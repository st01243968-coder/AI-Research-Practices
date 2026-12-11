import os
import sys

import pytest
import tensorflow as tf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
tf.config.experimental.enable_op_determinism()


@pytest.fixture(scope="session")
def zip_path():
    return os.path.join(ROOT, "data", "circles_96x96.zip")


@pytest.fixture(scope="session")
def cfg():
    import json
    return json.load(open(os.path.join(ROOT, "configs", "main.json"), encoding="utf-8"))
