"""Data shared by the tests of the extension."""

from __future__ import annotations

from typing import Any


#: A minimal but valid OpenAPI document, as stored by a sysadmin.
MINIMAL_SPEC: dict[str, Any] = {
    "openapi": "3.0.0",
    "info": {"title": "Custom API", "version": "1.2.3"},
    "paths": {
        "/custom_action": {
            "post": {
                "summary": "A custom action",
                "responses": {"200": {"description": "Successful response"}},
            }
        }
    },
}

#: A document with its keys in a deliberately unhelpful (non-alphabetical)
#: order: the order a sysadmin can paste. Storing and serving the document
#: must preserve this order instead of sorting it.
UNSORTED_SPEC: dict[str, Any] = {
    "paths": {
        "/zulu": {
            "post": {
                "summary": "Zulu",
                "responses": {"200": {"description": "Successful response"}},
            }
        },
        "/alpha": {"get": {"summary": "Alpha"}},
    },
    "openapi": "3.0.0",
    "info": {"version": "1.2.3", "title": "Custom API"},
}

#: The keys of :data:`UNSORTED_SPEC` in the order they are written above.
UNSORTED_SPEC_KEYS = ["paths", "openapi", "info"]
UNSORTED_SPEC_PATHS = ["/zulu", "/alpha"]
