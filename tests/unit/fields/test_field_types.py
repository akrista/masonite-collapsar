from masonite.tests import TestCase
from masoniteorm.models import Model
from src.collapsar.Resource import Resource
from src.collapsar.TextInput import TextInput
from src.collapsar.Boolean import Boolean
from src.collapsar.Password import Password
from src.collapsar.Calendar import Calendar
from src.collapsar.Id import Id
from src.collapsar.Select import Select
from src.collapsar.RichText import RichText
from src.collapsar.Image import Image


class User(Model):
    __fillable__ = ["name", "email", "password"]
    __auth__ = "email"


class UserResource(Resource):
    title = "User"
    model = User

    @classmethod
    def fields(cls):
        return [
            Id("Id", "id"),
            TextInput("Name", "name"),
            TextInput("Email", "email"),
            Password("Password", "password"),
        ]


class TestTextInput(TestCase):
    def test_creation(self):
        field = TextInput("Name", "name")
        self.assertEqual(field.name, "Name")
        self.assertEqual(field.attribute, "name")
        self.assertEqual(field.component, "TextField")

    def test_attribute_defaults_to_slugified_name(self):
        field = TextInput("First Name")
        self.assertEqual(field.attribute, "first_name")

    def test_rules(self):
        field = TextInput("Name", "name")
        field.rules("required", "max:255")
        self.assertEqual(field._rules, ("required", "max:255"))

    def test_readonly_true(self):
        field = TextInput("Name", "name")
        field.readonly(True)
        self.assertTrue(field.resolve_readonly())

    def test_readonly_false(self):
        field = TextInput("Name", "name")
        field.readonly(False)
        self.assertFalse(field.resolve_readonly())

    def test_readonly_with_callback(self):
        field = TextInput("Name", "name")
        field.readonly(lambda: True)
        self.assertTrue(field.resolve_readonly())

    def test_sortable(self):
        field = TextInput("Name", "name")
        self.assertTrue(field._sortable)
        field.sortable(False)
        self.assertFalse(field._sortable)

    def test_hide_from_index(self):
        field = TextInput("Name", "name")
        self.assertTrue(field.show_on_index())
        field.hide_from_index()
        self.assertFalse(field.show_on_index())

    def test_hide_from_index_with_bool(self):
        field = TextInput("Name", "name")
        field.hide_from_index(True)
        self.assertFalse(field.show_on_index())

    def test_json_serialize(self):
        field = TextInput("Name", "name")
        data = field.json_serialize()
        self.assertEqual(data["attribute"], "name")
        self.assertEqual(data["name"], "Name")
        self.assertEqual(data["component"], "TextField")
        self.assertEqual(data["field_name"], "TextInput")
        self.assertFalse(data["readonly"])
        self.assertFalse(data["computed"])

    def test_create_rules(self):
        field = TextInput("Name", "name")
        field.create_rules("required")
        self.assertEqual(field._create_rules, ("required",))

    def test_update_rules(self):
        field = TextInput("Name", "name")
        field.update_rules("nullable")
        self.assertEqual(field._update_rules, ("nullable",))


class TestBoolean(TestCase):
    def test_creation(self):
        field = Boolean("Active", "is_active")
        self.assertEqual(field.name, "Active")
        self.assertEqual(field.attribute, "is_active")
        self.assertEqual(field.component, "BooleanField")
        self.assertEqual(field.type, "boolean")

    def test_readonly(self):
        field = Boolean("Active", "is_active")
        field.readonly(True)
        self.assertTrue(field.resolve_readonly())

    def test_json_serialize_value_is_bool(self):
        field = Boolean("Active", "is_active")
        field.value = 1
        data = field.json_serialize()
        self.assertIsInstance(data["value"], bool)


class TestPassword(TestCase):
    def test_creation(self):
        field = Password("Password", "password")
        self.assertEqual(field.name, "Password")
        self.assertEqual(field.attribute, "password")
        self.assertEqual(field.component, "PasswordField")

    def test_update_rules(self):
        field = Password("Password", "password")
        field.update_rules("nullable", "min:8")
        self.assertEqual(field._update_rules, ("nullable", "min:8"))

    def test_hide_from_index(self):
        field = Password("Password", "password")
        self.assertTrue(field.show_on_index())
        field.hide_from_index()
        self.assertFalse(field.show_on_index())


class TestCalendar(TestCase):
    def test_creation(self):
        field = Calendar("Created at", "created_at")
        self.assertEqual(field.name, "Created at")
        self.assertEqual(field.attribute, "created_at")
        self.assertEqual(field.component, "CalendarField")
        self.assertEqual(field.type, "date")

    def test_get_date_format_date(self):
        field = Calendar("Created at", "created_at")
        self.assertEqual(field.get_date_format(), "%Y-%m-%d")

    def test_get_date_format_datetime(self):
        field = Calendar("Created at", "created_at")
        field.datetime()
        self.assertEqual(field.type, "datetime")
        self.assertEqual(field.get_date_format(), "%Y-%m-%d %H:%M:%S")

    def test_date_resets_to_date(self):
        field = Calendar("Created at", "created_at")
        field.datetime()
        field.date()
        self.assertEqual(field.type, "date")


class TestId(TestCase):
    def test_creation(self):
        field = Id("Id", "id")
        self.assertEqual(field.name, "Id")
        self.assertEqual(field.attribute, "id")
        self.assertEqual(field.component, "TextField")

    def test_json_serialize_has_primary_key(self):
        field = Id("Id", "id")
        data = field.json_serialize()
        self.assertTrue(data["primary_key"])

    def test_readonly(self):
        field = Id("Id", "id")
        field.readonly(True)
        self.assertTrue(field.resolve_readonly())


class TestSelect(TestCase):
    def test_creation(self):
        field = Select("Role", "role")
        self.assertEqual(field.name, "Role")
        self.assertEqual(field.attribute, "role")
        self.assertEqual(field.component, "SelectField")

    def test_options(self):
        field = Select("Role", "role")
        field.options([{"label": "Admin", "value": "admin"}, {"label": "User", "value": "user"}])
        self.assertEqual(len(field._options), 2)

    def test_json_serialize_includes_options(self):
        field = Select("Role", "role")
        opts = [{"label": "Admin", "value": "admin"}]
        field.options(opts)
        data = field.json_serialize()
        self.assertEqual(data["options"], opts)

    def test_get_display_value_with_dict_options(self):
        field = Select("Role", "role")
        field.options([{"label": "Admin", "value": "admin"}, {"label": "User", "value": "user"}])
        field.value = "admin"
        self.assertEqual(field.get_display_value(), "Admin")

    def test_get_display_value_no_match(self):
        field = Select("Role", "role")
        field.options([{"label": "Admin", "value": "admin"}])
        field.value = "unknown"
        self.assertEqual(field.get_display_value(), "unknown")

    def test_get_display_value_with_list_options(self):
        field = Select("Role", "role")
        field.options(["admin", "user"])
        field.value = "admin"
        self.assertEqual(field.get_display_value(), "admin")


class TestRichText(TestCase):
    def test_creation(self):
        field = RichText("Content", "content")
        self.assertEqual(field.name, "Content")
        self.assertEqual(field.attribute, "content")
        self.assertEqual(field.component, "RichTextField")

    def test_json_serialize_value_is_string(self):
        field = RichText("Content", "content")
        data = field.json_serialize()
        self.assertIsInstance(data["value"], str)


class TestImage(TestCase):
    def test_creation(self):
        field = Image("Avatar", "avatar")
        self.assertEqual(field.name, "Avatar")
        self.assertEqual(field.attribute, "avatar")
        self.assertEqual(field.component, "ImageField")
        self.assertEqual(field.type, "file")

    def test_readonly(self):
        field = Image("Avatar", "avatar")
        field.readonly(True)
        self.assertTrue(field.resolve_readonly())
