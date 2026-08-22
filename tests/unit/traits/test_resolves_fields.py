from masonite.tests import TestCase
from masoniteorm.models import Model
from src.collapsar.Resource import Resource
from src.collapsar.TextInput import TextInput
from src.collapsar.Password import Password
from src.collapsar.Id import Id
from src.collapsar.Boolean import Boolean


class User(Model):
    __fillable__ = ["id", "name", "email", "password", "is_active"]
    __auth__ = "email"


class Article(Model):
    __fillable__ = ["id", "title"]
    __auth__ = "id"


class UserResource(Resource):
    title = "User"
    model = User
    label = "name"

    @classmethod
    def fields(cls):
        return [
            Id("Id", "id"),
            TextInput("Name", "name").rules("required"),
            TextInput("Email", "email").rules("required"),
            Password("Password", "password"),
            Boolean("Active", "is_active"),
        ]


class ArticleResource(Resource):
    title = "Article"
    model = Article

    @classmethod
    def fields(cls):
        return [
            Id("Id", "id"),
            TextInput("Title", "title").hide_from_index(),
            TextInput("Body", "body"),
        ]


class TestResolvesFields(TestCase):
    def test_fields_returns_all_fields(self):
        self.assertEqual(len(UserResource.fields()), 5)

    def test_index_fields_filters_hidden(self):
        article_fields = ArticleResource.index_fields()
        names = [f.name for f in article_fields]
        self.assertIn("Id", names)
        self.assertIn("Body", names)
        self.assertNotIn("Title", names)

    def test_index_fields_all_show_by_default(self):
        user_fields = UserResource.index_fields()
        self.assertEqual(len(user_fields), 5)

    def test_creation_fields_excludes_readonly(self):
        resource_class = type(
            "TestResource",
            (Resource,),
            {
                "title": "Test",
                "model": User,
                "label": "name",
                "fields": classmethod(
                    lambda cls: [
                        Id("Id", "id").readonly(),
                        TextInput("Name", "name"),
                    ]
                ),
            },
        )
        fields = resource_class.creation_fields_without_readonly()
        names = [f.name for f in fields]
        self.assertIn("Name", names)
        self.assertNotIn("Id", names)

    def test_creation_fields_returns_all_fillable_fields(self):
        fields = UserResource.creation_fields()
        names = [f.name for f in fields]
        self.assertIn("Name", names)
        self.assertIn("Email", names)
        self.assertIn("Password", names)
        self.assertIn("Active", names)
        self.assertIn("Id", names)

    def test_filter_only_fillable_includes_fillable(self):
        fields = UserResource._filter_only_fillable(UserResource.fields())
        attributes = [f.attribute for f in fields]
        self.assertIn("name", attributes)
        self.assertIn("email", attributes)
        self.assertIn("password", attributes)
        self.assertIn("id", attributes)

    def test_filter_only_fillable_excludes_non_fillable(self):
        fields = ArticleResource._filter_only_fillable(ArticleResource.fields())
        attributes = [f.attribute for f in fields]
        self.assertIn("title", attributes)
        self.assertIn("id", attributes)
        self.assertNotIn("body", attributes)

    def test_creation_fields_show_on_creation_true(self):
        fields = UserResource.creation_fields()
        for field in fields:
            self.assertTrue(field.show_on_creation())

    def test_hide_from_index_affects_index_fields(self):
        fields = ArticleResource.index_fields()
        names = [f.name for f in fields]
        self.assertNotIn("Title", names)

    def test_index_fields_for_user_resource(self):
        user_fields = UserResource.index_fields()
        self.assertEqual(len(user_fields), 5)
