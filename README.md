# Pilgrim Orchestrator

Pilgrim Orchestrator exécute des stratégies Python dans un ordre défini par le projet client. Il peut aussi enregistrer des listeners pour relier ces séquences à des déclencheurs, par exemple des routes HTTP Flask.

## Installation

Installez la librairie dans votre environnement Python. Pour utiliser le listener Flask, installez aussi l’extra Flask :

```bash
pip install "pilgrim-orchestrator[flask]"
```

Si vous installez le projet depuis ses sources avec `uv`, vous pouvez utiliser `uv sync` pour l’environnement de développement.

## Organisation du projet client

Le package fourni à l’orchestrateur doit contenir un package `strategy`. Les modules de stratégies découverts doivent avoir un nom contenant `_strategy`.

```text
my_application/
├── strategy/
│   ├── __init__.py
│   └── import_data_strategy.py
├── listener/
│   ├── __init__.py
│   └── custom_listener.py       # facultatif
└── conf/
    ├── __init__.py
    └── strategy_sequences.py
```

Les classes de stratégie doivent hériter de `Strategy`. Les listeners client doivent hériter de `Listener` et être déclarés dans un module dont le nom contient `_listener`.

## Écrire une stratégie

Une stratégie implémente `process()`. Les paramètres sélectionnés par la séquence sont disponibles dans `self.listener_parameters`. Elle peut retourner une valeur et ajouter des objets à sauvegarder avec `add_object()`.

```python
from pilgrim_orchestrator.strategy.strategy import Strategy


class ImportDataStrategy(Strategy):
    def process(self):
        source = self.listener_parameters["source"]
        records = load_records(source)

        for record in records:
            self.add_object(record)

        return {"imported": len(records)}
```

`Strategy.run()` initialise les paramètres puis appelle `process()`. Le manager appelle la fonction de sauvegarde fournie à l’orchestrateur lorsqu’une stratégie a ajouté des objets.

## Définir les séquences

Dans `conf/strategy_sequences.py`, exposez un dictionnaire nommé `SEQUENCES`. Le niveau supérieur associe un type de déclencheur à des chemins ; chaque chemin contient la liste `STRATEGIES`.

```python
SEQUENCES = {
    "HTTP:POST": {
        "/imports": {
            "STRATEGIES": [
                {"ImportDataStrategy": ["source"]},
            ],
        },
    },
    "HTTP:GET": {
        "/health": {
            "STRATEGIES": ["HealthCheckStrategy"],
        },
    },
}
```

Une entrée peut être le nom d’une stratégie, ou un dictionnaire contenant un seul nom de stratégie et la liste des noms de paramètres à lui transmettre. Les valeurs de ces paramètres sont fournies à `run_sequence()` par le listener.

## Lancer l’orchestrateur

Fournissez le nom importable du package client et une fonction de sauvegarde. L’application hôte peut transmettre un contexte aux listeners via `listener_context` ; Pilgrim Orchestrator ne crée ni ne possède cette application.

```python
from pilgrim_orchestrator.pilgrim_orchestrator import PilgrimOrchestrator


def save_objects(objects):
    # Persister les objets avec le mécanisme de l’application.
    ...


orchestrator = PilgrimOrchestrator(
    package="my_application",
    save_object=save_objects,
)
orchestrator.run()
```

`run()` enregistre les listeners correspondant aux types de déclencheur présents dans `SEQUENCES`. Le package `my_application.listener` est facultatif : le listener Flask intégré peut être utilisé sans écrire de listener client.

## Intégration Flask

L’application Flask est créée et détenue par le projet client. Passez-la dans `listener_context` sous la clé `flask_app` :

```python
from flask import Flask
from pilgrim_orchestrator.pilgrim_orchestrator import PilgrimOrchestrator

app = Flask(__name__)

orchestrator = PilgrimOrchestrator(
    package="my_application",
    save_object=save_objects,
    listener_context={"flask_app": app},
)
orchestrator.run()

if __name__ == "__main__":
    app.run()
```

Le listener intégré prend en charge `HTTP:GET`, `HTTP:POST`, `HTTP:DELETE`, `HTTP:PUT` et `HTTP:PATCH`. Pour une stratégie qui demande le paramètre nommé `data`, le listener Flask transmet le JSON de la requête ; les paramètres de route sont également transmis à la séquence.

## Créer un listener

Un listener déclare les types de déclencheur qu’il prend en charge et implémente `register()` :

```python
from pilgrim_orchestrator.listener.listener import Listener


class QueueListener(Listener):
    SUPPORTED_TRIGGER_TYPES = ["QUEUE:MESSAGE"]

    def register(self, trigger_type, path, strategies, strategy_manager, **context):
        # Connecter le déclencheur au système de queue de l’application.
        ...
```

Les valeurs de `listener_context` sont transmises aux listeners sous forme d’arguments nommés. Un listener qui n’en a pas besoin peut les ignorer.

## Erreurs

Les erreurs de configuration héritent de `ConfigurationError` (`ValueError`). Elles couvrent notamment les stratégies inconnues, les séquences mal formées, les paramètres manquants et les déclarations en double. Le listener Flask lève `NoFlaskAppError` si `flask_app` n’a pas été fourni.
