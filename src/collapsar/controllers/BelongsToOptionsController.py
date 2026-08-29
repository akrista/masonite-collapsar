"""A BelongsToOptionsController Module."""
from masonite.controllers import Controller
from masonite.response import Response
from ..CollapsarRequest import CollapsarRequest
from ..BelongsTo import BelongsTo


class BelongsToOptionsController(Controller):
    """BelongsToOptionsController Controller Class."""

    def handle(
        self, collapsar_request: CollapsarRequest, response: Response, resource, field
    ):
        """Return paginated options for a BelongsTo field."""
        resource = collapsar_request.resource()

        if resource is None:
            return response.json({"success": False})

        belongs_to_field = next(
            (
                resource_field
                for resource_field in resource.fields()
                if resource_field.attribute == field and isinstance(resource_field, BelongsTo)
            ),
            None,
        )

        if belongs_to_field is None:
            return response.json({"success": False})

        return response.json(belongs_to_field.resolve_options(collapsar_request))
