from gettext import gettext as _

from django.core.management import CommandError

from pulpcore.plugin.models import Domain
from pulpcore.plugin.util import get_domain_pk


def add_domain_argument(parser):
    parser.add_argument(
        "--domain",
        default=None,
        help=_("Name of the domain the CallbackService belongs to. Defaults to `default`."),
    )


def get_domain_pk_option(options):
    """Return the pk of the domain named by `--domain`, or the current domain if not given."""
    name = options.get("domain")
    if not name:
        return get_domain_pk()
    try:
        return Domain.objects.get(name=name).pk
    except Domain.DoesNotExist as e:
        raise CommandError(_("Domain {name!r} does not exist.").format(name=name)) from e
