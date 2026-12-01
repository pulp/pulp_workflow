from django.core.management import BaseCommand

from pulp_workflow.app.management.utils import add_domain_argument, get_domain_pk_option
from pulp_workflow.app.models import CallbackService


class Command(BaseCommand):
    """
    Django management command for listing callback services.
    """

    help = "List all CallbackServices."

    def add_arguments(self, parser):
        add_domain_argument(parser)

    def handle(self, *args, **options):
        results = list(
            CallbackService.objects.filter(pulp_domain_id=get_domain_pk_option(options))
            .order_by("name")
            .values_list("name", flat=True)
        )
        output = "\n".join(results)
        if output:
            self.stdout.write(output)
