from typing import List
from ..Field import Field


class FillsFields:
    @classmethod
    def fill(cls, request, model):
        """Fill the model with request parameters"""
        return FillsFields.fill_fields(
            request, model, cls(model).creation_fields_without_readonly()
        )

    @classmethod
    def fill_fields(cls, request, model, fields: List[Field]) -> List:
        """Fill the model with request parameters"""
        return [
            model,
            list(
                map(lambda field: field.fill(request, model), fields),
            ),
        ]
