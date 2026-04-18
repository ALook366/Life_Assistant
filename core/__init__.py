"""
Ядро приложения DeepBuddy (Application Core).
Содержит бизнес-логику: Orchestrator и Use Cases.
"""

from .orchestrator import (
    Orchestrator,
    ServiceInfo,
    get_orchestrator,
    reset_orchestrator
)

from .use_cases import (
    BaseUseCase,
    UseCaseResult,
    SummaryUseCase,
    ShoppingUseCase,
    PlannerUseCase,
    CommunicationUseCase
)

__all__ = [
    "Orchestrator",
    "ServiceInfo",
    "get_orchestrator",
    "reset_orchestrator",
    "BaseUseCase",
    "UseCaseResult",
    "SummaryUseCase",
    "ShoppingUseCase",
    "PlannerUseCase",
    "CommunicationUseCase"
]
