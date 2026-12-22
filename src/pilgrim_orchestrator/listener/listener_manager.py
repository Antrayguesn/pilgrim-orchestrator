import importlib
import pkgutil
import inspect

from pilgrim_orchestrator.listener.listener import Listener

from pilgrim_orchestrator.error.configuration_error import AlreadyDeclaredListenerError, NoStrategySequenceError


class ListenerManager:
    def __init__(self, package_name, strategy_manager, listener_context=None):
        package = importlib.import_module(f"{__package__}")
        self.listeners = self.__load_listeners(package)

        try:
            package = importlib.import_module(f"{package_name}.listener")
            self.listeners.update(self.__load_listeners(package))
        except ModuleNotFoundError:
            pass

        try:
            package_sequence = importlib.import_module(f"{package_name}.conf.strategy_sequences")
        except ModuleNotFoundError as e:
            raise NoStrategySequenceError("No strategy_sequence defined") from e
        self.sequences = package_sequence.SEQUENCES

        self.strategy_manager = strategy_manager

        self.listener_context = listener_context

    def __load_listeners(self, package):
        listeners = {}
        for _, module_name, _ in pkgutil.walk_packages(package.__path__, prefix=f"{package.__name__}."):
            if "_listener" not in module_name:
                continue
            module = importlib.import_module(module_name)

            for _, obj in inspect.getmembers(module, inspect.isclass):
                if (
                    inspect.isclass(obj)
                    and obj.__module__ == module.__name__
                    and issubclass(obj, Listener)
                    and obj is not Listener
                ):
                    if obj.__name__ in listeners:
                        raise AlreadyDeclaredListenerError(f"{obj.__name__} as been already declarerd as listener")
                    listeners[obj.__name__] = obj

        return listeners

    def run(self):
        for listener_method, listener_paths in self.sequences.items():
            for path, config in listener_paths.items():
                for listener_name, listener in self.listeners.items():
                    if listener_method in listener.SUPPORTED_TRIGGER_TYPES:
                        strategies = config.get("STRATEGIES", [])
                        listener().register(listener_method, path, strategies, self.strategy_manager, **self.listener_context)
