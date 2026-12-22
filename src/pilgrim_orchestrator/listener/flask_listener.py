from flask import jsonify, request

from pilgrim_orchestrator.listener.listener import Listener
from pilgrim_orchestrator.error.errors import PilgrimError


class NoFlaskAppError(Exception):
    pass


class FlaskListener(Listener):
    SUPPORTED_TRIGGER_TYPES = ["HTTP:GET", "HTTP:POST", "HTTP:DELETE", "HTTP:PUT", "HTTP:PATCH"]

    def register(self, trigger_type, path, strategies, strategy_manager, **context):
        try:
            app = context["flask_app"]
        except KeyError as e:
            raise NoFlaskAppError("No flask_app defined for FlaskListener") from e

        def endpoint_function(strategies=strategies):
            def handler(**kwargs):
                needs_data = any(
                    value == "request_data"
                    for strategy in strategies
                    if isinstance(strategy, dict)
                    for value in strategy.values()
                )
                data = kwargs
                if needs_data:
                    data.update({"request_data": request.json})
                try:
                    response = strategy_manager.run_sequence(strategies, **data)
                except PilgrimError as e:
                    return jsonify, e.__class__.HTTP_CODE

                return jsonify(response)

            return handler

        method = trigger_type.split(":")[1]

        endpoint_name = f"{method}_{path.replace('/', '_')}".strip("_")
        app.route(path, methods=[method], endpoint=endpoint_name)(endpoint_function())
