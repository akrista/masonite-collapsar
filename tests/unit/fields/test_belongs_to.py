from unittest import mock
from masonite.tests import TestCase
from masoniteorm.models import Model
from src.collapsar.Resource import Resource
from src.collapsar.BelongsTo import BelongsTo
from src.collapsar.TextInput import TextInput
from src.collapsar.Id import Id


class User(Model):
    __fillable__ = ["name", "email"]

    @property
    def meta(self):
        return 1


class Article(Model):
    __fillable__ = ["title", "user_id"]

    @property
    def meta(self):
        return 1


class UserResource(Resource):
    title = "User"
    model = User
    label = "name"

    @classmethod
    def fields(cls):
        return [
            Id("Id", "id"),
            TextInput("Name", "name"),
        ]


class ArticleResource(Resource):
    title = "Articles"
    model = Article

    @classmethod
    def fields(cls):
        return [
            Id("Id", "id"),
            TextInput("Title", "title"),
            BelongsTo("User", "user", "UserResource"),
        ]


class TestBelongsTo(TestCase):
    def test_creation(self):
        field = BelongsTo("User", "user", UserResource)
        self.assertEqual(field.name, "User")
        self.assertEqual(field.attribute, "user")
        self.assertEqual(field.component, "BelongsToField")

    def test_find_resource_with_class(self):
        field = BelongsTo("User", "user", UserResource)
        self.assertEqual(field.resource, UserResource)

    def test_find_resource_with_string_resolves_from_container(self):
        field = BelongsTo("User", "user", "UserResource")
        self.assertTrue(hasattr(field, "resource"))
        self.assertTrue(field.resource is not None)

    def test_find_resource_with_invalid_string(self):
        with self.assertRaises(ValueError):
            BelongsTo("User", "user", "NonExistentResource")

    def test_relation_label_default_empty(self):
        field = BelongsTo("User", "user", UserResource)
        self.assertEqual(field.relation_label, "")

    def test_json_serialize_has_resource_name(self):
        field = BelongsTo("User", "user", UserResource)
        with mock.patch.object(field, "resolve_options", return_value=[]):
            data = field.json_serialize()
            self.assertEqual(data["resource"], "UserResource")

    def test_json_serialize_has_relation_urikey(self):
        field = BelongsTo("User", "user", UserResource)
        with mock.patch.object(field, "resolve_options", return_value=[]):
            data = field.json_serialize()
            self.assertEqual(data["relation_urikey"], "user")

    def test_json_serialize_component(self):
        field = BelongsTo("User", "user", UserResource)
        with mock.patch.object(field, "resolve_options", return_value=[]):
            data = field.json_serialize()
            self.assertEqual(data["component"], "BelongsToField")

    def test_article_resource_fields_contain_belongsto(self):
        fields = ArticleResource.fields()
        belongs_to_fields = [f for f in fields if isinstance(f, BelongsTo)]
        self.assertEqual(len(belongs_to_fields), 1)
        self.assertEqual(belongs_to_fields[0].name, "User")
