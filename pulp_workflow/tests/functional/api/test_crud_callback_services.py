"""Tests for the read-only CallbackService endpoint."""

import uuid
from pathlib import Path

import pytest


@pytest.mark.parallel
def test_read_callback_service(workflow_bindings, callback_service_factory):
    """A CallbackService added via the management command can be retrieved by href."""
    name = str(uuid.uuid4())
    cs = callback_service_factory(name=name, script="/bin/echo")
    fetched = workflow_bindings.CallbackServicesApi.read(cs.pulp_href)
    assert fetched.pulp_href == cs.pulp_href
    assert fetched.name == name
    # The management command stores the resolved script path.
    assert fetched.script == str(Path("/bin/echo").resolve())


@pytest.mark.parallel
def test_list_callback_services(workflow_bindings, callback_service_factory):
    """Listing and filtering CallbackServices."""
    name = str(uuid.uuid4())
    callback_service_factory(name=name)
    results = workflow_bindings.CallbackServicesApi.list(name=name)
    assert results.count == 1
    assert results.results[0].name == name


@pytest.mark.parallel
def test_callback_services_cannot_be_modified_via_api(workflow_bindings):
    """CallbackServices can only be added, changed, or removed by an administrator."""
    api = workflow_bindings.CallbackServicesApi
    for method in ("create", "update", "partial_update", "delete"):
        assert not hasattr(api, method)
