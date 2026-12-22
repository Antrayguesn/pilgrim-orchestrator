from pilgrim_orchestrator.listener.listener_manager import ListenerManager
from pilgrim_orchestrator.strategy.strategy_manager import StrategyManager


class PilgrimOrchestrator:
    def __init__(self, package, save_object, listener_context=None):
        self.strategy_manager = StrategyManager(save_object,
                                                package)

        self.listener_manager = ListenerManager(package,
                                                self.strategy_manager,
                                                listener_context=listener_context or {}
                                                )

    def run(self):
        self.listener_manager.run()
