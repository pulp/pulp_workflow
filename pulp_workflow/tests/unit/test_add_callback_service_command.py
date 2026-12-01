import pytest
from django.core.management import CommandError, call_command

from pulpcore.plugin.models import Domain

from pulp_workflow.app.models import CallbackService

pytestmark = pytest.mark.django_db


def test_add_callback_service_creates_row(tmp_path):
    """Happy path: command creates a CallbackService row pointing at the script."""
    script = tmp_path / "notify.sh"
    script.write_text("#!/bin/bash\necho hi\n")
    script.chmod(0o755)

    call_command("add-callback-service", "demo-cb", str(script))

    obj = CallbackService.objects.get(name="demo-cb")
    assert obj.script == str(script.resolve())


def test_add_callback_service_resolves_relative_path(tmp_path, monkeypatch):
    """A relative path is resolved to an absolute path before being persisted."""
    script = tmp_path / "notify.sh"
    script.write_text("#!/bin/bash\n")
    script.chmod(0o755)
    monkeypatch.chdir(tmp_path)

    call_command("add-callback-service", "demo-cb", "notify.sh")

    obj = CallbackService.objects.get(name="demo-cb")
    assert obj.script == str(script.resolve())


def test_add_callback_service_missing_script_raises(tmp_path):
    """A non-existent path is rejected by Path.resolve(strict=True)."""
    missing = tmp_path / "nope.sh"
    with pytest.raises(CommandError, match="nope.sh"):
        call_command("add-callback-service", "demo-cb", str(missing))
    assert not CallbackService.objects.filter(name="demo-cb").exists()


def test_add_callback_service_non_executable_raises(tmp_path):
    """The model's validate() rejects a non-executable script; surfaced as CommandError."""
    script = tmp_path / "notify.sh"
    script.write_text("#!/bin/bash\n")
    script.chmod(0o644)

    with pytest.raises(CommandError, match="not executable"):
        call_command("add-callback-service", "demo-cb", str(script))
    assert not CallbackService.objects.filter(name="demo-cb").exists()


def test_add_callback_service_duplicate_name_raises(tmp_path):
    """The unique_together(pulp_domain, name) constraint surfaces as a CommandError."""
    script = tmp_path / "notify.sh"
    script.write_text("#!/bin/bash\n")
    script.chmod(0o755)

    call_command("add-callback-service", "demo-cb", str(script))
    with pytest.raises(CommandError, match="already exists"):
        call_command("add-callback-service", "demo-cb", str(script))
    assert CallbackService.objects.filter(name="demo-cb").count() == 1


@pytest.mark.parametrize("name", ["", "   ", "\t\n"])
def test_add_callback_service_blank_name_raises(tmp_path, name):
    """Mirror the API serializer's non-blank `name` requirement."""
    script = tmp_path / "notify.sh"
    script.write_text("#!/bin/bash\n")
    script.chmod(0o755)

    with pytest.raises(CommandError, match="non-blank"):
        call_command("add-callback-service", name, str(script))
    assert not CallbackService.objects.exists()


def test_add_callback_service_domain(tmp_path):
    """`--domain` places the CallbackService in the named domain."""
    script = tmp_path / "notify.sh"
    script.write_text("#!/bin/bash\n")
    script.chmod(0o755)
    domain = Domain.objects.create(
        name="cb-domain", storage_class="pulpcore.app.models.storage.FileSystem"
    )

    call_command("add-callback-service", "demo-cb", str(script), "--domain", domain.name)

    assert CallbackService.objects.get(name="demo-cb").pulp_domain == domain


def test_add_callback_service_unknown_domain_raises(tmp_path):
    """An unknown `--domain` is rejected."""
    script = tmp_path / "notify.sh"
    script.write_text("#!/bin/bash\n")
    script.chmod(0o755)

    with pytest.raises(CommandError, match="does not exist"):
        call_command("add-callback-service", "demo-cb", str(script), "--domain", "nope")
    assert not CallbackService.objects.exists()


def test_callback_service_is_immutable(tmp_path):
    """Saving changes to an existing CallbackService is rejected."""
    script = tmp_path / "notify.sh"
    script.write_text("#!/bin/bash\n")
    script.chmod(0o755)
    call_command("add-callback-service", "demo-cb", str(script))

    obj = CallbackService.objects.get(name="demo-cb")
    obj.script = "/bin/echo"
    with pytest.raises(RuntimeError, match="immutable"):
        obj.save()
    assert CallbackService.objects.get(name="demo-cb").script == str(script.resolve())
