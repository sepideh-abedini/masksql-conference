import random
from abc import ABC, abstractmethod

import pandas as pd
from loguru import logger
from pandas import DataFrame
from pandas._libs.missing import NAType

from src.store.dp_repo_new import Datapoint


class Metric(ABC):
    numeric: bool = True
    gold: bool = False

    def __init__(self):
        pass

    @property
    def name(self):
        return self.__class__.__name__

    def calc(self, dp: Datapoint) -> float | NAType:
        try:
            return self._calc_internal(dp)
        except Exception as e:
            logger.warning(f"Failed to calculate metric {self.name}: {e}")
            return pd.NA

    def aggregate(self, rows: DataFrame) -> float:
        return rows[self.name].mean()

    @abstractmethod
    def _calc_internal(self, dp: Datapoint) -> float:
        pass
