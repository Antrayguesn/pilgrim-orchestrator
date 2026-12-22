from pilgrim_orchestrator.service.log import get_logger, log_event

INFO_RUN_STRATEGY = "INFO_001"
INFO_PROCESSING_DATA = "INFO_003"
INFO_END_STRATEGY_PROCESS = "INFO_004"


class Strategy:
    """
    Classe mère représentant une stratégie de traitement par lots.
    """

    def __init__(self):
        """
        Initialise un objet Stragegy avec les répertoires d'entrée et de sortie.
        """
        self.STRATEGY_CODE = "001"
        self.objects_to_save = []
        self.listener_parameters = {}
        self.logger = get_logger()

    def log(self, code, msg, **kwargs):
        log_event(self.logger, code=code, msg=msg, service_code=self.STRATEGY_CODE, **kwargs)

    def process(self):
        """
        Traite les données chargées.

        Raises:
            NotImplementedError: Cette méthode doit être implémentée par les sous-classes.
        """
        raise NotImplementedError("La méthode 'process' doit être implémentée par les sous-classes.")

    def run(self, **kwargs) -> dict:
        """
        Exécute la stratégie complète de traitement par lots.
        """
        self.log(INFO_RUN_STRATEGY, f"Run strategy {self.__class__.__name__}")

        self.log(INFO_PROCESSING_DATA, "Processing data ...")
        self.listener_parameters = kwargs
        return_value = self.process()

        self.log(INFO_END_STRATEGY_PROCESS, "End of strategy")
        return return_value

    def add_object(self, obj):
        self.objects_to_save.append(obj)

    def get_objects(self):
        return self.objects_to_save

    def clear_objects(self):
        self.objects_to_save.clear()
