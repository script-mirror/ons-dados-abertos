import os
from abc import ABC, abstractmethod
from middle.utils import setup_logger
from typing import Optional
from middle.utils import Constants
logger = setup_logger()
constants = Constants()

class TasksInterface(ABC):
    
    def __init__(self):
        pass

    @abstractmethod
    def run_workflow(self):
        pass
    
    @abstractmethod
    def run_process(self):
        pass
        