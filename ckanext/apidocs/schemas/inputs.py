"""Input schemas and parameter mappings for CKAN actions.

The output schemas (``Package``, ``Resource``, ...) describe the objects
returned by CKAN. Many action parameters accept smaller dictionaries that
only carry the keys documented for that action, for example a group
membership ``{"name": "joe", "capacity": "member"}`` instead of a full
``User`` object. This module defines those input schemas and the parameter
mapping of the core CKAN actions that use them.
"""

from __future__ import annotations

from typing import Any


def _ref(name: str) -> dict[str, str]:
    return {"$ref": f"#/components/schemas/{name}"}


def _array_of(name: str) -> dict[str, Any]:
    return {"type": "array", "items": _ref(name)}


def extra_schema() -> dict[str, Any]:
    """Schema of a package/group extra item."""
    return {
        "type": "object",
        "properties": {
            "key": {
                "type": "string",
                "description": "The key of the extra metadata item",
            },
            "value": {
                "type": "string",
                "description": "The value of the extra metadata item",
            },
            "deleted": {
                "type": "boolean",
                "description": "Mark the extra item as deleted",
            },
        },
        "required": ["key", "value"],
    }


def tag_input_schema() -> dict[str, Any]:
    """Schema of a tag dictionary accepted as action input."""
    return {
        "type": "object",
        "properties": {
            "name": {"type": "string", "description": "The tag name"},
            "vocabulary_id": {
                "type": "string",
                "description": "The id or name of the tag vocabulary",
            },
        },
        "required": ["name"],
    }


def resource_input_schema() -> dict[str, Any]:
    """Schema of a resource dictionary accepted by ``package_create``."""
    return {
        "type": "object",
        "properties": {
            "url": {"type": "string", "description": "The resource URL"},
            "description": {"type": "string"},
            "format": {"type": "string"},
            "hash": {"type": "string"},
            "name": {"type": "string"},
            "resource_type": {"type": "string"},
            "mimetype": {"type": "string"},
            "mimetype_inner": {"type": "string"},
            "cache_url": {"type": "string"},
            "size": {"type": "integer"},
            "created": {"type": "string", "format": "date-time"},
            "last_modified": {"type": "string", "format": "date-time"},
            "cache_last_updated": {
                "type": "string",
                "format": "date-time",
            },
        },
    }


def group_ref_schema() -> dict[str, Any]:
    """Schema of a group reference accepted by ``package_create``."""
    return {
        "type": "object",
        "properties": {
            "id": {"type": "string", "description": "The id of the group"},
            "name": {
                "type": "string",
                "description": "The name of the group",
            },
            "title": {"type": "string"},
        },
        "anyOf": [{"required": ["id"]}, {"required": ["name"]}],
    }


def package_ref_schema() -> dict[str, Any]:
    """Schema of a package reference accepted by group/organization actions."""
    return {
        "type": "object",
        "properties": {
            "name": {
                "type": "string",
                "description": "The id or name of the dataset",
            },
            "title": {"type": "string"},
        },
        "required": ["name"],
    }


def membership_schema() -> dict[str, Any]:
    """Schema of a user or group membership dictionary."""
    return {
        "type": "object",
        "properties": {
            "name": {
                "type": "string",
                "description": "The id or name of the user or group",
            },
            "capacity": {
                "type": "string",
                "description": "The capacity of the membership",
            },
        },
        "required": ["name"],
    }


def component_schemas() -> dict[str, dict[str, Any]]:
    """Input component schemas added to the generated OpenAPI document."""
    return {
        "Extra": extra_schema(),
        "TagInput": tag_input_schema(),
        "ResourceInput": resource_input_schema(),
        "GroupRef": group_ref_schema(),
        "PackageRef": package_ref_schema(),
        "Membership": membership_schema(),
    }


#: Parameter schemas of the core actions whose docstrings enumerate the keys
#: accepted in nested dictionaries. Kept as data so the schema builder stays
#: free of action specific conditionals.
CORE_ACTION_PARAMETER_SCHEMAS: dict[str, dict[str, dict[str, Any]]] = {
    "package_create": {
        "resources": _array_of("ResourceInput"),
        "tags": _array_of("TagInput"),
        "extras": _array_of("Extra"),
        "groups": _array_of("GroupRef"),
    },
    "group_create": {
        "extras": _array_of("Extra"),
        "packages": _array_of("PackageRef"),
        "groups": _array_of("Membership"),
        "users": _array_of("Membership"),
    },
    "organization_create": {
        "extras": _array_of("Extra"),
        "packages": _array_of("PackageRef"),
        "users": _array_of("Membership"),
    },
    "vocabulary_create": {
        "tags": _array_of("TagInput"),
    },
}
