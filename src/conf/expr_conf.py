from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel

from src.conf.expr_conf_tpl import ExperimentConfigTemplate


class ExperimentConfig(ExperimentConfigTemplate):
    f1: str
    f2: str
    f3: str
