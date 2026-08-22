from unittest.mock import patch, MagicMock
from masonite.tests import TestCase
from src.collapsar.Resource import Resource
from src.collapsar.BelongsTo import BelongsTo


class FakeModel:
    """A fake model instance with dict-like access."""

    def __init__(self, **kwargs):
        self._data = kwargs
        self.id = kwargs.get("id")

    def __getitem__(self, key):
        return self._data[key]


class Post(FakeModel):
    pass


class User(FakeModel):
    pass


class PostResource(Resource):
    label = "title"
    model = None
    title = "Post"


class UserResource(Resource):
    label = "name"
    model = None
    title = "User"


class CallableLabelResource(Resource):
    model = None
    title = "Callable"

    def label(self):
        return f"#{self.resource['id']} {self.resource['username']}"


class TestBelongsToLabel(TestCase):
    """Test BelongsTo field resolves labels from resource.label, not hardcoded 'name'."""

    def _make_field(self, resource_cls):
        """Create a BelongsTo field with a mocked resource."""
        field = BelongsTo.__new__(BelongsTo)
        field.name = "Related"
        field.attribute = "related_id"
        field.resource = resource_cls
        field.component = "BelongsToField"
        field.relation_label = ""
        field._options = []
        return field

    def test_label_from_string_attribute(self):
        """Resource with label='title' should use item.title for labels."""
        resource = self._make_field(PostResource)
        posts = [
            Post(id=1, title="First Post"),
            Post(id=2, title="Second Post"),
        ]
        with patch.object(PostResource, "model") as mock_model:
            mock_model.all.return_value = posts
            options = resource.resolve_options()

        assert options == [
            {"label": "First Post", "value": 1},
            {"label": "Second Post", "value": 2},
        ]

    def test_label_from_name_attribute(self):
        """Resource with label='name' should use item.name for labels."""
        resource = self._make_field(UserResource)
        users = [
            User(id=1, name="Alice"),
            User(id=2, name="Bob"),
        ]
        with patch.object(UserResource, "model") as mock_model:
            mock_model.all.return_value = users
            options = resource.resolve_options()

        assert options == [
            {"label": "Alice", "value": 1},
            {"label": "Bob", "value": 2},
        ]

    def test_label_from_callable(self):
        """Resource with callable label should invoke it per item."""
        resource = self._make_field(CallableLabelResource)
        items = [
            FakeModel(id=1, username="alice"),
            FakeModel(id=2, username="bob"),
        ]
        with patch.object(CallableLabelResource, "model") as mock_model:
            mock_model.all.return_value = items
            options = resource.resolve_options()

        assert options == [
            {"label": "#1 alice", "value": 1},
            {"label": "#2 bob", "value": 2},
        ]
