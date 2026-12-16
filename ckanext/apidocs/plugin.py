"""The ckanext-apidocs plugin."""

from __future__ import annotations

from ckan import plugins as p
from ckan.common import CKANConfig
from ckan.plugins import toolkit as tk
from ckan.types import CKANApp

from ckanext.apidocs import helpers, views

#: Flask's ``MAX_FORM_MEMORY_SIZE`` used for the admin editor. The generated
#: OpenAPI document (~520 KB pretty printed) exceeds Flask's 500 KB default,
#: so posting it as a multipart form field (the editor's "Format" button)
#: would otherwise be rejected with a 413.
MAX_FORM_MEMORY_SIZE = 2 * 1024 * 1024


@tk.blanket.actions
@tk.blanket.auth_functions
@tk.blanket.config_declarations
@tk.blanket.validators
class ApidocsPlugin(p.SingletonPlugin):
    """Document the API of a CKAN instance with Swagger UI."""
    p.implements(p.IConfigurer)
    p.implements(p.IBlueprint)
    p.implements(p.IClick)
    p.implements(p.IMiddleware)

    # IConfigurer

    def update_config(self, config_: CKANConfig):
        tk.add_template_directory(config_, "templates")
        tk.add_resource("assets", "apidocs")

        helpers.invalidate_cache()

    # IBlueprint

    def get_blueprint(self):
        return views.get_blueprints()

    # IClick

    def get_commands(self):
        from ckanext.apidocs import cli

        return cli.get_commands()

    # IMiddleware

    def make_middleware(self, app: CKANApp, config: CKANConfig) -> CKANApp:
        app.config["MAX_FORM_MEMORY_SIZE"] = MAX_FORM_MEMORY_SIZE
        return app

    def make_error_log_middleware(
        self, app: CKANApp, config: CKANConfig
    ) -> CKANApp:
        return app
