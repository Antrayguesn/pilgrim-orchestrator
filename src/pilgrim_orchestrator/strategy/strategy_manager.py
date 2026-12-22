import importlib
import inspect
import pkgutil
import time

from pilgrim_orchestrator.error.configuration_error import (
    InvalidStrategySequenceError,
    MissingStrategyParameterError,
    UnknownStrategyError,
    AlreadyDeclaredStrategyError
)
from pilgrim_orchestrator.service.log import get_logger, log_event
from pilgrim_orchestrator.strategy.strategy import Strategy

ERROR_INVALID_STRATEGY = "ERROR_001"
ERROR_MISSING_PARAMETER = "ERROR_002"

INFO_END_PROCESS = "INFO_001"
INFO_RUN_STRATEGIES = "INFO_002"
INFO_WRITING_DATA = "INFO_003"


class StrategyManager:
    def __init__(self, save_object, package_name: str):
        package = importlib.import_module(f"{package_name}.strategy")
        self.strategies = self.__load_strategies(package)

        self.save_object = save_object
        self.SERVICE_CODE = "000"

        self.logger = get_logger()

    def __load_strategies(self, package):
        strategies = {}
        for _, module_name, _ in pkgutil.walk_packages(package.__path__, prefix=f"{package.__name__}."):
            if "_strategy" not in module_name:
                continue
            module = importlib.import_module(module_name)

            for _, obj in inspect.getmembers(module, inspect.isclass):
                if (
                    inspect.isclass(obj)
                    and obj.__module__ == module.__name__
                    and issubclass(obj, Strategy)
                    and obj is not Strategy
                ):
                    if obj.__name__ in strategies:
                        raise AlreadyDeclaredStrategyError(f"{obj.__name__} is already declared as Strategy")
                    strategies[obj.__name__] = obj

        return strategies

    def run_sequence(self, sequence, **kwargs):
        log_event(self.logger, INFO_RUN_STRATEGIES, f"Run strategies {sequence}", service_code=self.SERVICE_CODE)

        return_strategy = None
        strategy_running = None

        for index, strategy in enumerate(sequence):
            if isinstance(strategy, dict):
                if len(strategy) != 1:
                    raise InvalidStrategySequenceError(
                        f"Strategy sequence entry {index} must contain exactly one strategy name; "
                        f"found {len(strategy)}."
                    )
                for strat, args in strategy.items():
                    strategy_running = self._get_strategy(strat, index)
                    if not isinstance(args, (list, tuple)):
                        raise InvalidStrategySequenceError(
                            f"Parameters for strategy '{strat}' at sequence entry {index} "
                            f"must be a list or tuple of parameter names; got {type(args).__name__}."
                        )
                    missing = [arg for arg in args if arg not in kwargs]
                    if missing:
                        names = ", ".join(repr(name) for name in missing)
                        message = (
                            f"Strategy '{strat}' at sequence entry {index} requires missing parameter(s): {names}. "
                            f"Provided parameters: {', '.join(sorted(kwargs)) or '(none)'}."
                        )
                        log_event(
                            self.logger,
                            ERROR_MISSING_PARAMETER,
                            message,
                            service_code=self.SERVICE_CODE,
                            strategy_name=strat,
                            missing_parameters=missing,
                        )
                        raise MissingStrategyParameterError(message)
                    params = {arg: kwargs[arg] for arg in args}
                    t1 = time.perf_counter()
                    return_strategy = strategy_running.run(**params)
                    t2 = time.perf_counter()
                    log_event(
                        self.logger,
                        INFO_END_PROCESS,
                        f"End of strategy {strat}",
                        service_code=self.SERVICE_CODE,
                        strategy_name=strat,
                        spent_time_ms=(t2 - t1) * 1000,
                    )

            elif isinstance(strategy, str):
                strategy_running = self._get_strategy(strategy, index)
                t1 = time.perf_counter()
                return_strategy = strategy_running.run()
                t2 = time.perf_counter()

                log_event(
                    self.logger,
                    INFO_END_PROCESS,
                    f"End of strategy {strategy}",
                    service_code=self.SERVICE_CODE,
                    strategy_name=strategy,
                    spent_time_ms=(t2 - t1) * 1000,
                )
            else:
                log_event(
                    self.logger,
                    ERROR_INVALID_STRATEGY,
                    f"Paramater not reconized {strategy}",
                    service_code=self.SERVICE_CODE,
                )
                raise InvalidStrategySequenceError(
                    f"Strategy sequence entry {index} must be a strategy name or a one-item mapping; "
                    f"got {type(strategy).__name__}: {strategy!r}."
                )

            if strategy_running:
                objects = strategy_running.get_objects()
                if objects:
                    self.save_object(objects)

        log_event(self.logger, INFO_END_PROCESS, "End of process", service_code=self.SERVICE_CODE)
        return return_strategy

    def _get_strategy(self, name, sequence_index):
        try:
            return self.strategies[name]()
        except KeyError as error:
            available = ", ".join(sorted(self.strategies)) or "(none discovered)"
            message = (
                f"Unknown strategy '{name}' at sequence entry {sequence_index}. "
                f"Available strategies: {available}."
            )
            log_event(
                self.logger,
                ERROR_INVALID_STRATEGY,
                message,
                service_code=self.SERVICE_CODE,
                strategy_name=name,
                sequence_index=sequence_index,
            )
            raise UnknownStrategyError(message) from error
