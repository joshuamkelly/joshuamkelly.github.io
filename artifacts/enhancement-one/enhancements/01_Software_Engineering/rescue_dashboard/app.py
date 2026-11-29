"""Application factory and local entry point."""

import atexit
from dash import Dash
from .config import Settings
from .repository import FixtureRepository, MongoRepository, DataUnavailable
from .layout import build_layout
from .callbacks import register_callbacks


def create_app(settings=None, repository=None):
    settings = settings or Settings.from_env()
    if repository is None:
        repository = FixtureRepository() if settings.demo else MongoRepository(settings)
        atexit.register(repository.close)
    app = Dash(__name__, title="Animal Rescue Dashboard")
    app.layout = lambda: build_layout(settings.demo)
    register_callbacks(app, repository)
    return app


def main():
    try:
        app = create_app()
    except (ValueError, DataUnavailable) as exc:
        raise SystemExit(str(exc)) from None
    app.run(host="127.0.0.1", port=8050, debug=False)


if __name__ == "__main__":
    main()
