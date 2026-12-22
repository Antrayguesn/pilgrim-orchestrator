class ConfigurationError(ValueError):
    """Raised when an orchestration configuration cannot be executed."""


class UnknownStrategyError(ConfigurationError):
    """Raised when a sequence refers to a strategy that was not discovered."""


class NoStrategySequenceError(ConfigurationError):
    """Raised when a sequence refers to a strategy that was not discovered."""


class MissingStrategyParameterError(ConfigurationError):
    """Raised when a strategy configuration refers to a missing runtime parameter."""


class InvalidStrategySequenceError(ConfigurationError):
    """Raised when an entry in a strategy sequence has an unsupported shape."""


class AlreadyDeclaredStrategyError(ConfigurationError):
    """Raised when an entry a strategy has been already registred."""


class AlreadyDeclaredListenerError(ConfigurationError):
    """Raised when an entry a listener has been already registred."""
