import json
import logging
import time

LOG_LEVEL = {
    "INFO": logging.INFO,
    "DEBUG": logging.DEBUG,
    "ERROR": logging.ERROR,
    "WARNING": logging.WARNING,
    "EXCEPTION": logging.FATAL
}


class NoLoggerLevelFoundError(Exception):
    pass


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": int(time.time()),
            "severity": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        event = getattr(record, "event", None)
        if event:
            payload.update(event)

        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)

        return json.dumps(payload, ensure_ascii=False, default=str)


def configure_json_logging(level=logging.INFO, logger="pilgrim_orchestrator"):
    logger = logging.getLogger(logger)
    logger.setLevel(level)

    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(JsonFormatter)
        logger.addHandler(handler)

    logger.propagate = False
    return logger


def get_logger(name: str = "pilgrim_orchestrator") -> logging.Logger:
    return logging.getLogger(name)


def log_event(logger: logging.Logger, code, msg, **kwargs):
    severity = code.split("_")[0]

    try:
        log_level = LOG_LEVEL[severity]
    except KeyError as e:
        raise NoLoggerLevelFoundError from e

    logger.log(log_level, msg, extra={"event": {"code": code, **kwargs}})
