class Listener:
    SUPPORTED_TRIGGER_TYPES = []

    def register(self, trigger_type, path, strategies, strategy_manager, **context):
        raise NotImplementedError("La méthode 'process' doit être implémentée par les sous-classes.")
