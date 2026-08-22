from masonite.tests import TestCase, DatabaseTransactions
from masoniteorm.models import Model
from src.collapsar.Resource import Resource
from src.collapsar.TextInput import TextInput
from src.collapsar.Password import Password
from src.collapsar.Id import Id


class User(Model):
    __fillable__ = ["name", "email", "password"]
    __auth__ = "email"

    @property
    def meta(self):
        return 1


class UserResource(Resource):
    title = "User"
    model = User
    label = "name"
    group = "Authentication"
    search_fields = ["name", "email"]
    index = 10

    def to_string(self):
        return self.model.__name__

    @classmethod
    def fields(cls):
        return [
            Id("Id", "id"),
            TextInput("Name", "name"),
            TextInput("Email", "email"),
            Password("Password", "password"),
            TextInput("Created At", "created_at"),
        ]

    @classmethod
    def index_fields(cls):
        return ("id", "name", "email", "created_at", "updated_at")


class CallableLabelResource(Resource):
    title = "Callable"
    model = User
    label = lambda self: self.resource["first_name"] + " " + self.resource["last_name"]

    @classmethod
    def fields(cls):
        return []


class TestResources(TestCase):
    def test_resource_can_get_fields(self):
        ur = UserResource
        self.assertEqual(len(ur.fields()), 5)

    def test_resolve_label_with_string(self):
        resource = UserResource({"name": "John", "email": "john@test.com"})
        self.assertEqual(resource.resolve_label(), "John")

    def test_resolve_label_with_callable(self):
        resource = CallableLabelResource(
            {"first_name": "Jane", "last_name": "Doe"}
        )
        self.assertEqual(resource.resolve_label(), "Jane Doe")

    def test_get_urikey(self):
        self.assertEqual(UserResource.get_urikey(), "user")

    def test_get_title(self):
        self.assertEqual(UserResource.get_title(), "User")

    def test_title_attribute(self):
        self.assertEqual(UserResource.title, "User")

    def test_model_attribute(self):
        self.assertEqual(UserResource.model, User)

    def test_label_attribute(self):
        self.assertEqual(UserResource.label, "name")

    def test_search_fields_attribute(self):
        self.assertEqual(UserResource.search_fields, ["name", "email"])

    def test_group_attribute(self):
        self.assertEqual(UserResource.group, "Authentication")

    def test_index_attribute(self):
        self.assertEqual(UserResource.index, 10)

    def test_default_group(self):
        class MinimalResource(Resource):
            model = User

            @classmethod
            def fields(cls):
                return []

        self.assertEqual(MinimalResource.group, "Resources")

    def test_default_index(self):
        class MinimalResource(Resource):
            model = User

            @classmethod
            def fields(cls):
                return []

        self.assertEqual(MinimalResource.index, 100)

    def test_default_search_fields(self):
        class MinimalResource(Resource):
            model = User

            @classmethod
            def fields(cls):
                return []

        self.assertEqual(MinimalResource.search_fields, ["id"])

    def test_get_model(self):
        self.assertEqual(UserResource.get_model(), User)

    def test_new_model(self):
        instance = UserResource.new_model()
        self.assertIsInstance(instance, User)

    def test_json_serialize(self):
        data = UserResource.json_serialize()
        self.assertEqual(data["title"], "User")
        self.assertEqual(data["group"], "Authentication")
        self.assertEqual(data["urikey"], "user")

    def test_fields_return_correct_types(self):
        fields = UserResource.fields()
        self.assertIsInstance(fields[0], Id)
        self.assertIsInstance(fields[1], TextInput)
        self.assertIsInstance(fields[3], Password)

    def test_to_string(self):
        resource = UserResource()
        self.assertEqual(resource.to_string(), "User")

    def test_resource_init_stores_resource(self):
        data = {"name": "Test"}
        resource = UserResource(data)
        self.assertEqual(resource.resource, data)

    def test_get_model_returns_model_class(self):
        self.assertTrue(UserResource.get_model().__name__, "User")
