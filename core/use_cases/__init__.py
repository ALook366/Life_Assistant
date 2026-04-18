"""
Модуль Use Cases (стратегий) DeepBuddy.
Каждая функция бота реализуется как отдельный Use Case.
"""

from .base import BaseUseCase, UseCaseResult
from .summary import SummaryUseCase
from .shopping import ShoppingUseCase
from .planner import PlannerUseCase
from .communication import CommunicationUseCase

__all__ = [
    "BaseUseCase",
    "UseCaseResult",
    "SummaryUseCase",
    "ShoppingUseCase",
    "PlannerUseCase",
    "CommunicationUseCase"
]
