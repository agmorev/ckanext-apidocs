"""Tests for ckanext.apidocs.schemas.schema."""

from __future__ import annotations

import ckan.plugins as p

from ckanext.apidocs import helpers
from ckanext.apidocs.schemas import schema

from .test_utils import _implementations


class DocstringKeysPlugin:
    name = "docstring_keys"

    def get_actions(self):
        return {"docstring_keys_thing": _docstring_keys_action}


def _docstring_keys_action(context, data_dict):
    '''Create a thing.

    :param items: a list of dictionaries each with keys ``'name'`` (string)
        and optionally ``'flag'`` (bool)
    :type items: list of dictionaries
    '''
    return {}


def test_build_components_includes_entity_and_input_schemas():
    components = schema.build_components("Authorization")
    schemas = components["schemas"]

    assert set(schemas) >= {
        "Package",
        "Resource",
        "Organization",
        "Group",
        "User",
        "Extra",
        "TagInput",
        "ResourceInput",
        "GroupRef",
        "PackageRef",
        "Membership",
    }
    for name in ("Package", "Resource", "Organization", "Group", "User"):
        assert schemas[name]["type"] == "object"
        assert schemas[name]["properties"]["id"] == {"type": "string"}


def test_input_schemas_document_required_keys():
    components = schema.build_components("Authorization")
    schemas = components["schemas"]

    assert schemas["Extra"]["required"] == ["key", "value"]
    assert schemas["TagInput"]["required"] == ["name"]
    assert schemas["PackageRef"]["required"] == ["name"]
    assert schemas["Membership"]["required"] == ["name"]
    assert schemas["GroupRef"]["anyOf"] == [
        {"required": ["id"]},
        {"required": ["name"]},
    ]
    assert set(schemas["ResourceInput"]["properties"]) >= {
        "url",
        "name",
        "format",
        "size",
    }


def test_package_schema_references_relation_schemas():
    package = schema.package_schema()

    assert package["properties"]["resources"] == {
        "type": "array",
        "items": {"$ref": "#/components/schemas/Resource"},
    }
    assert package["properties"]["groups"] == {
        "type": "array",
        "items": {"$ref": "#/components/schemas/Group"},
    }
    assert package["properties"]["organization"] == {
        "$ref": "#/components/schemas/Organization"
    }


def test_entity_schemas_use_component_references():
    group = schema.group_schema()
    organization = schema.organization_schema()

    assert group["properties"]["packages"]["items"] == {
        "$ref": "#/components/schemas/Package"
    }
    assert group["properties"]["users"]["items"] == {
        "$ref": "#/components/schemas/User"
    }
    assert organization["properties"]["packages"]["items"] == {
        "$ref": "#/components/schemas/Package"
    }
    assert organization["properties"]["users"]["items"] == {
        "$ref": "#/components/schemas/User"
    }


def test_action_parameters_use_input_schemas():
    spec = helpers.build_openapi_spec()

    package_create = spec["paths"]["/package_create"]["post"]
    properties = package_create["requestBody"]["content"][
        "application/json"
    ]["schema"]["properties"]

    assert properties["resources"]["items"] == {
        "$ref": "#/components/schemas/ResourceInput"
    }
    assert properties["groups"]["items"] == {
        "$ref": "#/components/schemas/GroupRef"
    }
    assert properties["extras"]["items"] == {
        "$ref": "#/components/schemas/Extra"
    }
    assert properties["tags"]["items"] == {
        "$ref": "#/components/schemas/TagInput"
    }

    group_create = spec["paths"]["/group_create"]["post"]
    properties = group_create["requestBody"]["content"][
        "application/json"
    ]["schema"]["properties"]

    assert properties["packages"]["items"] == {
        "$ref": "#/components/schemas/PackageRef"
    }
    assert properties["groups"]["items"] == {
        "$ref": "#/components/schemas/Membership"
    }
    assert properties["users"]["items"] == {
        "$ref": "#/components/schemas/Membership"
    }

    organization_create = spec["paths"]["/organization_create"]["post"]
    properties = organization_create["requestBody"]["content"][
        "application/json"
    ]["schema"]["properties"]

    assert properties["packages"]["items"] == {
        "$ref": "#/components/schemas/PackageRef"
    }
    assert properties["users"]["items"] == {
        "$ref": "#/components/schemas/Membership"
    }


def test_entity_dictionary_parameters_reference_component_schemas():
    spec = helpers.build_openapi_spec()

    operation = spec["paths"]["/resource_create_default_resource_views"][
        "post"
    ]
    properties = operation["requestBody"]["content"][
        "application/json"
    ]["schema"]["properties"]

    assert properties["resource"]["allOf"] == [
        {"$ref": "#/components/schemas/Resource"}
    ]
    assert properties["package"]["allOf"] == [
        {"$ref": "#/components/schemas/Package"}
    ]


def test_lists_of_entity_names_remain_strings():
    spec = helpers.build_openapi_spec()

    operation = spec["paths"]["/group_list"]["get"]
    parameters = {
        parameter["name"]: parameter for parameter in operation["parameters"]
    }

    assert parameters["groups"]["schema"] == {
        "type": "array",
        "items": {"type": "string"},
    }

    operation = spec["paths"]["/organization_list"]["get"]
    parameters = {
        parameter["name"]: parameter for parameter in operation["parameters"]
    }

    assert parameters["organizations"]["schema"] == {
        "type": "array",
        "items": {"type": "string"},
    }


def test_scalar_entity_identifiers_remain_strings():
    assert schema.schema_from_type("string", "package_id") == {
        "type": "string"
    }
    assert schema.schema_from_type("string", "user") == {"type": "string"}


def test_list_of_dictionaries_without_an_entity_becomes_objects():
    assert schema.schema_from_type(
        "list of dictionaries", "data"
    ) == {
        "type": "array",
        "items": {"type": "object"},
    }


def test_entity_schema_can_be_inferred_from_the_type_hint():
    assert schema.schema_from_type(
        "list of resource dictionaries", "items"
    ) == {
        "type": "array",
        "items": {"$ref": "#/components/schemas/Resource"},
    }


def test_description_is_wrapped_around_refs():
    assert schema._with_description(
        {"$ref": "#/components/schemas/Package"}, "a dataset"
    ) == {
        "allOf": [{"$ref": "#/components/schemas/Package"}],
        "description": "a dataset",
    }
    assert schema._with_description(
        {"type": "string"}, "a name"
    ) == {"type": "string", "description": "a name"}


def test_docstring_keys_are_parsed_into_an_object_schema():
    description = (
        "a list of dictionaries each with keys ``'name'`` "
        "(string, the id or name of the dataset) and optionally "
        "``'title'`` (string, the title of the dataset)"
    )

    assert schema.schema_from_type(
        "list of dictionaries", "items", description
    ) == {
        "type": "array",
        "items": {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "title": {"type": "string"},
            },
            "required": ["name"],
        },
    }


def test_docstring_keys_support_one_or_more_alternatives():
    description = (
        "each group dictionary should have one or more of the following "
        "keys which identify an existing group: ``'id'`` (the id of the "
        "group, string), or ``'name'`` (the name of the group, string)"
    )

    assert schema.schema_from_type(
        "list of dictionaries", "groups", description
    ) == {
        "type": "array",
        "items": {
            "type": "object",
            "properties": {
                "id": {"type": "string"},
                "name": {"type": "string"},
            },
            "anyOf": [
                {"required": ["id"]},
                {"required": ["name"]},
            ],
        },
    }


def test_docstring_keys_stop_at_unrelated_text():
    description = (
        "a list of dictionaries each with key ``'name'`` (string) and "
        "optionally ``'capacity'`` (string), for example ``'member'``"
    )

    assert schema.schema_from_type(
        "list of dictionaries", "users", description
    )["items"]["properties"] == {
        "name": {"type": "string"},
        "capacity": {"type": "string"},
    }


def test_docstring_fallback_is_ignored_for_scalar_parameters():
    description = "a dictionary with keys ``'name'`` and value ``'test'``"

    assert schema.schema_from_type("string", "name", description) == {
        "type": "string"
    }


def test_docstring_keys_are_used_for_generated_actions(monkeypatch):
    monkeypatch.setattr(
        p,
        "PluginImplementations",
        _implementations(p.IActions, DocstringKeysPlugin()),
    )

    spec = helpers.build_openapi_spec()
    operation = spec["paths"]["/docstring_keys_thing"]["post"]
    property_schema = operation["requestBody"]["content"][
        "application/json"
    ]["schema"]["properties"]["items"]

    assert property_schema == {
        "type": "array",
        "items": {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "flag": {"type": "boolean"},
            },
            "required": ["name"],
        },
        "description": (
            "a list of dictionaries each with keys ``'name'`` (string) "
            "and optionally ``'flag'`` (bool)"
        ),
    }
