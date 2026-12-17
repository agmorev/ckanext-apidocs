"""OpenAPI document, operation and component factories.

Nothing in this module keeps mutable module level state: every public
function returns freshly built objects, so generating the specification
more than once (for example after a configuration change) can never leak
data between the calls.
"""

from __future__ import annotations

import copy
import re
from typing import Any, Mapping, Sequence

from ckanext.apidocs import config as apidocs_config
from ckanext.apidocs.schemas import inputs


DOCS_BASE_URL = "https://docs.ckan.org/en/{version}/api/index.html"
SUCCESS_DESCRIPTION = "Successful response"
ERROR_SCHEMA_REF = "#/components/schemas/Error"

_ENTITY_SCHEMA_NAMES = {
    "package": "Package",
    "dataset": "Package",
    "resource": "Resource",
    "organization": "Organization",
    "organisation": "Organization",
    "group": "Group",
    "user": "User",
}

_ENTITY_PARAM_NAMES = {
    "package": "Package",
    "packages": "Package",
    "dataset": "Package",
    "datasets": "Package",
    "resource": "Resource",
    "resources": "Resource",
    "organization": "Organization",
    "organizations": "Organization",
    "organisation": "Organization",
    "organisations": "Organization",
    "group": "Group",
    "groups": "Group",
    "user": "User",
    "users": "User",
}

_ENTITY_HINT_RE = re.compile(
    r"\b(package|dataset|resource|organi[sz]ation|group|user)s?\s+"
    r"(?:dict|dictionar)"
)

_KEY_CUE_RE = re.compile(
    r"\b(?:with|have|has|had|contains?|containing)\s+"
    r"(?P<one_or_more>one\s+or\s+more\s+of\s+the\s+following\s+)?keys?\b",
    re.IGNORECASE,
)
_QUOTED_KEY_RE = re.compile(
    r"``'([A-Za-z_][A-Za-z0-9_]*)'``|'([A-Za-z_][A-Za-z0-9_]*)'"
)
_KEY_PAREN_RE = re.compile(r"\s*\((?P<hint>[^()]*)\)")
_PARENTHESIZED_RE = re.compile(r"\([^()]*\)")
_WORD_RE = re.compile(r"[a-z]+")
_CONNECTOR_WORDS = frozenset(
    {
        "and",
        "or",
        "optionally",
        "optional",
        "also",
        "plus",
        "the",
        "following",
        "one",
        "more",
        "of",
    }
)

ERROR_RESPONSES: dict[str, str] = {
    "400": "Bad request - the parameters sent are invalid",
    "401": "Unauthorized - an API token is required",
    "403": "Forbidden - the user is not allowed to perform this action",
    "404": "Not found - the requested object does not exist",
}


def api_token_schema() -> dict[str, Any]:
    """Schema of the ``api_token_create`` result."""
    return {
        "type": "object",
        "properties": {
            "id": {
                "type": "string",
                "example": "rD7p2jJ7tLXtudlv0cO9BBjPLBwSXG4-WrEwGlGJUc0",
            },
            "name": {"type": "string", "example": "testapi"},
            "user_id": {
                "type": "string",
                "example": "11928daa-1864-4fe9-9571-91155db317d2",
            },
            "created_at": {
                "type": "string",
                "example": "2026-01-03T20:59:47.740897",
            },
            "last_access": {"type": "string", "example": "null"},
        },
    }


def _schema_ref(name: str) -> dict[str, str]:
    """Reference to a component schema."""
    return {"$ref": f"#/components/schemas/{name}"}


def _extra_schema() -> dict[str, Any]:
    return {
        "type": "object",
        "properties": {
            "key": {"type": "string"},
            "value": {"type": "string"},
            "deleted": {"type": "boolean"},
        },
    }


def _tag_schema() -> dict[str, Any]:
    return {
        "type": "object",
        "properties": {
            "id": {"type": "string"},
            "name": {"type": "string"},
            "display_name": {"type": "string"},
            "vocabulary_id": {"type": "string"},
            "state": {"type": "string"},
        },
    }


def resource_schema() -> dict[str, Any]:
    """Schema of a CKAN resource."""
    return {
        "type": "object",
        "properties": {
            "id": {"type": "string"},
            "package_id": {"type": "string"},
            "name": {"type": "string"},
            "description": {"type": "string"},
            "url": {"type": "string"},
            "format": {"type": "string"},
            "mimetype": {"type": "string"},
            "mimetype_inner": {"type": "string"},
            "hash": {"type": "string"},
            "size": {"type": "integer"},
            "state": {"type": "string"},
            "resource_type": {"type": "string"},
            "position": {"type": "integer"},
            "url_type": {"type": "string"},
            "datastore_active": {"type": "boolean"},
            "created": {"type": "string", "format": "date-time"},
            "last_modified": {"type": "string", "format": "date-time"},
            "cache_url": {"type": "string"},
            "cache_last_updated": {"type": "string", "format": "date-time"},
            "metadata_modified": {"type": "string", "format": "date-time"},
            "extras": {"type": "object"},
        },
    }


def package_schema() -> dict[str, Any]:
    """Schema of a CKAN package (dataset)."""
    return {
        "type": "object",
        "properties": {
            "id": {"type": "string"},
            "name": {"type": "string"},
            "title": {"type": "string"},
            "notes": {"type": "string"},
            "url": {"type": "string"},
            "version": {"type": "string"},
            "state": {"type": "string"},
            "private": {"type": "boolean"},
            "author": {"type": "string"},
            "author_email": {"type": "string"},
            "maintainer": {"type": "string"},
            "maintainer_email": {"type": "string"},
            "license_id": {"type": "string"},
            "type": {"type": "string"},
            "owner_org": {"type": "string"},
            "creator_user_id": {"type": "string"},
            "metadata_created": {"type": "string", "format": "date-time"},
            "metadata_modified": {"type": "string", "format": "date-time"},
            "num_resources": {"type": "integer"},
            "num_tags": {"type": "integer"},
            "resources": {"type": "array", "items": _schema_ref("Resource")},
            "tags": {"type": "array", "items": _tag_schema()},
            "extras": {"type": "array", "items": _extra_schema()},
            "groups": {"type": "array", "items": _schema_ref("Group")},
            "organization": _schema_ref("Organization"),
        },
    }


def organization_schema() -> dict[str, Any]:
    """Schema of a CKAN organization."""
    return {
        "type": "object",
        "properties": {
            "id": {"type": "string"},
            "name": {"type": "string"},
            "title": {"type": "string"},
            "description": {"type": "string"},
            "image_url": {"type": "string"},
            "type": {"type": "string"},
            "state": {"type": "string"},
            "approval_status": {"type": "string"},
            "is_organization": {"type": "boolean", "example": True},
            "created": {"type": "string", "format": "date-time"},
            "package_count": {"type": "integer"},
            "extras": {"type": "array", "items": _extra_schema()},
            "tags": {"type": "array", "items": _tag_schema()},
            "users": {"type": "array", "items": _schema_ref("User")},
            "packages": {"type": "array", "items": _schema_ref("Package")},
        },
    }


def group_schema() -> dict[str, Any]:
    """Schema of a CKAN group."""
    return {
        "type": "object",
        "properties": {
            "id": {"type": "string"},
            "name": {"type": "string"},
            "title": {"type": "string"},
            "description": {"type": "string"},
            "image_url": {"type": "string"},
            "type": {"type": "string"},
            "state": {"type": "string"},
            "approval_status": {"type": "string"},
            "is_organization": {"type": "boolean", "example": False},
            "created": {"type": "string", "format": "date-time"},
            "package_count": {"type": "integer"},
            "extras": {"type": "array", "items": _extra_schema()},
            "tags": {"type": "array", "items": _tag_schema()},
            "users": {"type": "array", "items": _schema_ref("User")},
            "groups": {"type": "array", "items": _schema_ref("Group")},
            "packages": {"type": "array", "items": _schema_ref("Package")},
        },
    }


def user_schema() -> dict[str, Any]:
    """Schema of a CKAN user."""
    return {
        "type": "object",
        "properties": {
            "id": {"type": "string"},
            "name": {"type": "string"},
            "fullname": {"type": "string"},
            "email": {"type": "string", "format": "email"},
            "about": {"type": "string"},
            "image_url": {"type": "string"},
            "display_name": {"type": "string"},
            "state": {"type": "string"},
            "sysadmin": {"type": "boolean"},
            "email_hash": {"type": "string"},
            "number_created_packages": {"type": "integer"},
            "number_of_edits": {"type": "integer"},
            "created": {"type": "string", "format": "date-time"},
            "last_modified": {"type": "string", "format": "date-time"},
            "activity_streams_email_notifications": {"type": "boolean"},
            "plugin_extras": {"type": "object"},
        },
    }


def error_schema() -> dict[str, Any]:
    """Schema of a CKAN error response."""
    return {
        "type": "object",
        "properties": {
            "help": {
                "type": "string",
                "description": "URL of the error documentation",
            },
            "success": {"type": "boolean", "example": False},
            "error": {
                "type": "object",
                "properties": {
                    "message": {"type": "string"},
                    "type": {"type": "string"},
                    "__type": {"type": "string"},
                },
            },
        },
    }


def success_schema() -> dict[str, Any]:
    """Schema of a successful CKAN action response."""
    return {
        "type": "object",
        "properties": {
            "help": {"type": "string"},
            "success": {"type": "boolean", "example": True},
            "result": {
                "description": "Result of the action, its shape depends on "
                "the action itself",
            },
        },
    }


def security_schemes(token_header: str) -> dict[str, Any]:
    """Security schemes supported by CKAN."""
    return {
        "ApiKeyAuth": {
            "type": "apiKey",
            "in": "header",
            "name": token_header,
            "description": "Paste your CKAN API key here (found on your user "
            f"profile). The key will be sent in the {token_header} header "
            "without any prefix.",
        }
    }


def build_components(token_header: str) -> dict[str, Any]:
    """Reusable components of the specification."""
    return {
        "schemas": {
            "APIToken": api_token_schema(),
            "Error": error_schema(),
            "Package": package_schema(),
            "Resource": resource_schema(),
            "Organization": organization_schema(),
            "Group": group_schema(),
            "User": user_schema(),
            **inputs.component_schemas(),
        },
        "securitySchemes": security_schemes(token_header),
    }


def build_info(*, title: str, description: str, version: str) -> dict[str, Any]:
    return {
        "title": title,
        "description": description,
        "version": version,
    }


def build_external_docs(ckan_version: str) -> dict[str, str]:
    return {
        "description": "Find out more about CKAN API",
        "url": DOCS_BASE_URL.format(version=ckan_version) + "#api-guide",
    }


def build_tags(methods: Sequence[str], ckan_version: str) -> list[dict[str, Any]]:
    """Tags used to group operations, one per enabled HTTP method."""
    descriptions = {
        method["name"]: method["description"]
        for method in apidocs_config.API_METHODS
    }

    return [
        {
            "name": method,
            "description": descriptions.get(method, ""),
            "externalDocs": build_external_docs(ckan_version)
            | {
                "description": "Find out more",
                "url": DOCS_BASE_URL.format(version=ckan_version)
                + f"#module-ckan.logic.action.{method.lower()}",
            },
        }
        for method in methods
    ]


def core_action_external_docs(
    module: str, action_name: str, ckan_version: str
) -> dict[str, str]:
    """Link to the reference documentation of a core CKAN action."""
    return {
        "url": DOCS_BASE_URL.format(version=ckan_version)
        + f"#ckan.logic.action.{module}.{action_name}"
    }


def build_spec(
    *,
    base_path: str | None = None,
    openapi_version: str | None = None,
    title: str | None = None,
    description: str | None = None,
    version: str | None = None,
    methods: Sequence[str] | None = None,
    token_header: str | None = None,
) -> dict[str, Any]:
    """Build an empty OpenAPI document, ready to be filled with paths.

    All arguments default to the corresponding configuration settings, read
    at call time.
    """
    base_path = base_path or apidocs_config.apidocs_base_path()
    openapi_version = (openapi_version or apidocs_config.apidocs_openapi_version())
    title = title or apidocs_config.apidocs_title()
    description = description or apidocs_config.apidocs_description()
    version = version or apidocs_config.apidocs_spec_version()
    methods = list(methods or apidocs_config.apidocs_allowed_api_methods())
    token_header = token_header or apidocs_config.apidocs_token_header()
    ckan_version = apidocs_config.CKAN_VERSION

    return {
        "openapi": openapi_version,
        "info": build_info(title=title, description=description, version=version),
        "externalDocs": build_external_docs(ckan_version),
        "servers": [{"url": base_path}],
        "tags": build_tags(methods, ckan_version),
        "paths": {},
        "components": build_components(token_header),
    }


def build_responses() -> dict[str, Any]:
    """Default responses shared by every operation."""
    responses: dict[str, Any] = {
        "200": {
            "description": SUCCESS_DESCRIPTION,
            "content": {
                "application/json": {"schema": success_schema()},
            },
        }
    }

    for status, description in ERROR_RESPONSES.items():
        responses[status] = {
            "description": description,
            "content": {
                "application/json": {
                    "schema": {"$ref": ERROR_SCHEMA_REF},
                },
            },
        }

    return responses


def build_operation(
    *,
    method: str,
    summary: str,
    operation_id: str,
    description: str = "",
    parameters: list[dict[str, Any]] | None = None,
    request_body: dict[str, Any] | None = None,
    badges: Sequence[str] | None = None,
    external_docs: Mapping[str, str] | None = None,
    security: bool = True,
) -> dict[str, Any]:
    """Build a single OpenAPI operation object."""
    operation: dict[str, Any] = {
        "tags": [method],
        "summary": summary,
        "operationId": operation_id,
        "description": description,
        "responses": build_responses(),
    }

    if parameters:
        operation["parameters"] = parameters

    if request_body:
        operation["requestBody"] = request_body

    if badges:
        operation["x-badges"] = list(badges)

    if external_docs:
        operation["externalDocs"] = dict(external_docs)

    if security:
        operation["security"] = [{"ApiKeyAuth": []}]

    return operation


def schema_from_type(
    type_hint: str | None,
    name: str = "",
    description: str = "",
) -> dict[str, Any]:
    """Turn a docstring type hint into a JSON schema fragment.

    Object parameters whose description enumerates their keys are build from
    those keys. Parameters that carry CKAN objects (packages, resources,
    organizations, groups and users) are linked to the component schemas
    instead of being rendered as plain strings or untyped objects.
    """
    hint = (type_hint or "").lower()
    is_list = any(
        marker in hint for marker in ("list", "array", "[]", "sequence")
    )

    if description and _is_object_hint(hint):
        object_schema = _object_schema_from_description(description)
        if object_schema is not None:
            if is_list:
                return {"type": "array", "items": object_schema}
            return object_schema

    entity = _entity_schema_for(name, hint)

    if entity:
        ref = _schema_ref(entity)
        if is_list:
            return {"type": "array", "items": ref}
        return ref

    if not hint:
        return {"type": "string"}

    item_hint = hint.replace("list of", "").replace("list", "")
    item_hint = item_hint.replace("array", "").replace("[]", "")

    if is_list:
        return {"type": "array", "items": _scalar_schema(item_hint)}

    if _is_object_hint(hint):
        return {"type": "object"}

    return _scalar_schema(hint)


def _object_schema_from_description(
    description: str,
) -> dict[str, Any] | None:
    """Build an object schema from an explicit list of keys in a description.

    Only descriptions that introduce the keys with a phrase such as "with
    keys" or "should have keys" are parsed; everything else is left to the
    type hint heuristics.
    """
    cue = _KEY_CUE_RE.search(description)
    if not cue:
        return None

    one_or_more = bool(cue.group("one_or_more"))
    match = _QUOTED_KEY_RE.search(description, cue.end())
    if match is None:
        return None

    properties: dict[str, dict[str, Any]] = {}
    required: list[str] = []
    previous_end = cue.end()
    connector_words: list[str] = []

    while match is not None:
        if properties:
            connector = description[previous_end:match.start()]
            connector_words = _connector_words(connector)
            if not all(
                word in _CONNECTOR_WORDS for word in connector_words
            ):
                break
        else:
            connector_words = []

        key = match.group(1) or match.group(2)
        hint_match = _KEY_PAREN_RE.match(description, match.end())
        hint = hint_match.group("hint") if hint_match else ""
        properties[key] = {"type": _key_type(hint)}

        optional = bool(
            {"optional", "optionally"}.intersection(connector_words)
        )
        if not one_or_more and not optional:
            required.append(key)

        previous_end = (
            hint_match.end() if hint_match is not None else match.end()
        )
        match = _QUOTED_KEY_RE.search(description, previous_end)

    if not properties:
        return None

    object_schema: dict[str, Any] = {
        "type": "object",
        "properties": properties,
    }
    if required:
        object_schema["required"] = required
    if one_or_more:
        object_schema["anyOf"] = [
            {"required": [key]} for key in properties
        ]

    return object_schema


def _connector_words(text: str) -> list[str]:
    """Words left in a fragment between two documented keys."""
    without_parentheses = _PARENTHESIZED_RE.sub(" ", text)
    return _WORD_RE.findall(without_parentheses.lower())


def _key_type(hint: str) -> str:
    """JSON schema type of a key from the parenthetical in its description."""
    lowered = hint.lower()

    if "bool" in lowered:
        return "boolean"
    if "int" in lowered:
        return "integer"
    if "float" in lowered or "number" in lowered:
        return "number"

    return "string"


def _entity_schema_for(name: str, hint: str) -> str | None:
    """Name of the component schema of an object-like parameter, if any."""
    if not _is_object_hint(hint):
        return None

    entity = _ENTITY_PARAM_NAMES.get(name.lower())
    if entity:
        return entity

    match = _ENTITY_HINT_RE.search(hint)
    if match:
        return _ENTITY_SCHEMA_NAMES.get(match.group(1))

    return None


def _is_object_hint(hint: str) -> bool:
    return any(
        marker in hint for marker in ("dict", "mapping", "object")
    )


def _scalar_schema(hint: str) -> dict[str, Any]:
    if "int" in hint:
        return {"type": "integer"}

    if "bool" in hint:
        return {"type": "boolean"}

    if "float" in hint or "number" in hint or "decimal" in hint:
        return {"type": "number"}

    if _is_object_hint(hint):
        return {"type": "object"}

    return {"type": "string"}


def build_parameters(
    params: Mapping[str, Mapping[str, Any]],
    overrides: Mapping[str, Mapping[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Build query parameters for a GET operation."""
    return [
        {
            "name": name,
            "in": "query",
            "required": bool(info.get("required")),
            "schema": _parameter_schema(name, info, overrides),
            "description": info.get("description", ""),
        }
        for name, info in params.items()
    ]


def build_request_body(
    params: Mapping[str, Mapping[str, Any]],
    overrides: Mapping[str, Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """Build the request body of a non-GET operation."""
    properties = {}
    required = []

    for name, info in params.items():
        schema = _parameter_schema(name, info, overrides)
        properties[name] = _with_description(
            schema, info.get("description")
        )

        if info.get("required"):
            required.append(name)

    body_schema: dict[str, Any] = {
        "type": "object",
        "properties": properties,
    }
    if required:
        body_schema["required"] = required

    return {
        "content": {
            "application/json": {"schema": body_schema},
            "application/x-www-form-urlencoded": {"schema": body_schema},
        }
    }


def _parameter_schema(
    name: str,
    info: Mapping[str, Any],
    overrides: Mapping[str, Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """Schema of a single action parameter."""
    if overrides and name in overrides:
        return copy.deepcopy(dict(overrides[name]))

    return schema_from_type(
        info.get("type"), name, info.get("description", "")
    )


def _with_description(
    schema: dict[str, Any], description: str | None
) -> dict[str, Any]:
    """Attach a description to a property schema.

    OpenAPI 3.0 ignores sibling properties of ``$ref``, so references are
    wrapped into ``allOf`` before adding the description.
    """
    if not description:
        return schema

    if "$ref" in schema:
        return {"allOf": [schema], "description": description}

    return {**schema, "description": description}
