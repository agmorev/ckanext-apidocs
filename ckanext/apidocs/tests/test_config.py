"""Tests for ckanext.apidocs.config."""

from __future__ import annotations

import pytest

from ckanext.apidocs import config


def test_allowed_users_is_empty_by_default(ckan_config):
    assert config.apidocs_allowed_users() == []


def test_allowed_users_parses_the_config_option(ckan_config):
    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(
            ckan_config, "ckanext.apidocs.allowed_users", "editor api_bot"
        )

        assert config.apidocs_allowed_users() == ["editor", "api_bot"]


def test_every_user_is_allowed_without_the_allowlist(ckan_config):
    assert config.apidocs_allows_user("editor")
    assert config.apidocs_allows_user("anyone")
    assert config.apidocs_allows_user(None)


def test_allowed_users_only_match_the_listed_names(ckan_config):
    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(ckan_config, "ckanext.apidocs.allowed_users", "editor")

        assert config.apidocs_allows_user("editor")
        assert not config.apidocs_allows_user("someone-else")
        assert not config.apidocs_allows_user(None)
        assert not config.apidocs_allows_user("")


def test_allowed_users_ignore_the_name_case(ckan_config):
    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(ckan_config, "ckanext.apidocs.allowed_users", "Editor")

        assert config.apidocs_allows_user("editor")
        assert config.apidocs_allows_user("EDITOR")


def test_sysadmin_only_is_disabled_by_default(ckan_config):
    assert not config.apidocs_sysadmin_only()
    assert config.apidocs_allows_user("anyone")
    assert config.apidocs_allows_user("anyone", sysadmin=True)


def test_sysadmin_only_only_allows_sysadmins(ckan_config):
    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(ckan_config, "ckanext.apidocs.sysadmin_only", True)

        assert config.apidocs_sysadmin_only()
        assert config.apidocs_allows_user("someone", sysadmin=True)
        assert not config.apidocs_allows_user("someone")
        assert not config.apidocs_allows_user(None)


def test_sysadmin_only_takes_precedence_over_the_allowlist(ckan_config):
    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(ckan_config, "ckanext.apidocs.sysadmin_only", True)
        patch.setitem(ckan_config, "ckanext.apidocs.allowed_users", "editor")

        assert config.apidocs_allows_user("someone", sysadmin=True)
        assert not config.apidocs_allows_user("editor")


def test_access_is_public_when_nothing_is_configured(ckan_config):
    assert not config.apidocs_access_restricted()


@pytest.mark.parametrize(
    "key,value",
    [
        ("ckanext.apidocs.require_login", True),
        ("ckanext.apidocs.sysadmin_only", True),
        ("ckanext.apidocs.allowed_users", "editor"),
    ],
)
def test_access_is_restricted_when_an_option_is_set(ckan_config, key, value):
    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(ckan_config, key, value)

        assert config.apidocs_access_restricted()


# token header


def test_token_header_comes_from_the_config_option(ckan_config):
    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(
            ckan_config, "ckanext.apidocs.token_header", "X-API-Key"
        )
        patch.setitem(ckan_config, "apitoken_header_name", "X-Other")

        assert config.apidocs_token_header() == "X-API-Key"


def test_token_header_falls_back_to_apitoken_header_name(ckan_config):
    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(ckan_config, "ckanext.apidocs.token_header", "")
        patch.setitem(
            ckan_config, "apitoken_header_name", "X-CKAN-API-TOKEN"
        )

        assert config.apidocs_token_header() == "X-CKAN-API-TOKEN"


def test_token_header_falls_back_to_authorization(ckan_config):
    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(ckan_config, "ckanext.apidocs.token_header", "")
        patch.setitem(ckan_config, "apitoken_header_name", "")

        assert config.apidocs_token_header() == "Authorization"


# UI configuration


def test_ui_config_defaults(ckan_config):
    with pytest.MonkeyPatch.context() as patch:
        for key in (
            "ckanext.apidocs.ui.validator_url",
            "ckanext.apidocs.ui.persist_authorization",
            "ckanext.apidocs.ui.doc_expansion",
            "ckanext.apidocs.ui.filter",
            "ckanext.apidocs.ui.try_it_out",
            "ckanext.apidocs.ui.deep_linking",
        ):
            patch.delitem(ckan_config, key, raising=False)

        assert config.apidocs_ui_config() == {
            "docExpansion": "list",
            "deepLinking": True,
            "filter": True,
            "persistAuthorization": True,
            "tryItOutEnabled": True,
            "validatorUrl": None,
        }


def test_ui_config_maps_the_options(ckan_config):
    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(
            ckan_config,
            "ckanext.apidocs.ui.validator_url",
            "https://validator.example.com",
        )
        patch.setitem(
            ckan_config, "ckanext.apidocs.ui.persist_authorization", False
        )
        patch.setitem(ckan_config, "ckanext.apidocs.ui.doc_expansion", "full")
        patch.setitem(ckan_config, "ckanext.apidocs.ui.filter", False)
        patch.setitem(ckan_config, "ckanext.apidocs.ui.try_it_out", False)
        patch.setitem(ckan_config, "ckanext.apidocs.ui.deep_linking", False)

        assert config.apidocs_ui_config() == {
            "docExpansion": "full",
            "deepLinking": False,
            "filter": False,
            "persistAuthorization": False,
            "tryItOutEnabled": False,
            "validatorUrl": "https://validator.example.com",
            "supportedSubmitMethods": [],
        }


def test_disabling_try_it_out_disables_all_submit_methods(ckan_config):
    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(ckan_config, "ckanext.apidocs.ui.try_it_out", False)

        ui = config.apidocs_ui_config()

    assert ui["tryItOutEnabled"] is False
    assert ui["supportedSubmitMethods"] == []


def test_enabling_try_it_out_keeps_the_swagger_defaults(ckan_config):
    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(ckan_config, "ckanext.apidocs.ui.try_it_out", True)

        ui = config.apidocs_ui_config()

    assert ui["tryItOutEnabled"] is True
    assert "supportedSubmitMethods" not in ui


def test_doc_expansion_falls_back_to_the_default(ckan_config):
    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(
            ckan_config, "ckanext.apidocs.ui.doc_expansion", "unknown"
        )

        assert config.apidocs_ui_config()["docExpansion"] == "list"


def test_empty_validator_url_disables_the_validator(ckan_config):
    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(ckan_config, "ckanext.apidocs.ui.validator_url", "")

        assert config.apidocs_ui_config()["validatorUrl"] is None
