
from abc import ABC, abstractmethod
from decimal import Decimal


class FineCalculationStrategy(ABC):

    @abstractmethod
    def calculate(
        self,
        loan,
        configuration,
        holidays=None,
        as_of_date=None,
    ):
        pass
