from typing import Dict, Type
from app.TasksInterface import TasksInterface
from app.tasks import (
    DadosHidraulicosPorReservatorio,
    DadosHidraulicosPorSubsistema,
)
PRODUCT_MAPPING: Dict[str, Type[TasksInterface]] = {
    "dados_hidraulicos_uhe": DadosHidraulicosPorReservatorio,
    "dados_hidraulicos_subsistema": DadosHidraulicosPorSubsistema,
}