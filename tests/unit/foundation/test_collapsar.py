import os
import tempfile
import shutil

from masonite.tests import TestCase
from src.collapsar.foundation.Collapsar import Collapsar
from src.collapsar.Resource import Resource
from src.collapsar.TextInput import TextInput
from src.collapsar.Id import Id


class MockApplication:
    def __init__(self, base_path):
        self.base_path = base_path


RESOURCE_FILE = '''\
from masoniteorm.models import Model
from src.collapsar.Resource import Resource
from src.collapsar.TextInput import TextInput
from src.collapsar.Id import Id


class DummyModel(Model):
    __fillable__ = ["name"]


class TestCollapsarResource(Resource):
    title = "Test"
    model = DummyModel
    label = "name"

    @classmethod
    def fields(cls):
        return [
            Id("Id", "id"),
            TextInput("Name", "name"),
        ]
'''

RESOURCE_FILE_2 = '''\
from masoniteorm.models import Model
from src.collapsar.Resource import Resource
from src.collapsar.TextInput import TextInput


class AnotherModel(Model):
    __fillable__ = ["title"]


class SecondResource(Resource):
    title = "Second"
    model = AnotherModel

    @classmethod
    def fields(cls):
        return [
            TextInput("Title", "title"),
        ]
'''


class TestCollapsar(TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.resources_dir = os.path.join(self.tmpdir, "app", "collapsar", "resources")
        os.makedirs(self.resources_dir)
        open(os.path.join(self.resources_dir, "__init__.py"), "w").close()
        self.app = MockApplication(self.tmpdir)

    def tearDown(self):
        shutil.rmtree(self.tmpdir)

    def _make_collapsar(self):
        collapsar = Collapsar.__new__(Collapsar)
        collapsar.application = self.app
        collapsar.resources = []
        return collapsar

    def test_register_resources_finds_resource_subclasses(self):
        with open(os.path.join(self.resources_dir, "TestResource.py"), "w") as f:
            f.write(RESOURCE_FILE)
        collapsar = self._make_collapsar()
        collapsar.register_resources("app/collapsar/resources")
        self.assertGreaterEqual(len(collapsar.resources), 1)

    def test_get_resources_returns_list(self):
        with open(os.path.join(self.resources_dir, "TestResource.py"), "w") as f:
            f.write(RESOURCE_FILE)
        collapsar = self._make_collapsar()
        collapsar.register_resources("app/collapsar/resources")
        resources = collapsar.get_resources()
        self.assertIsInstance(resources, list)

    def test_register_resources_empty_dir(self):
        collapsar = self._make_collapsar()
        collapsar.register_resources("app/collapsar/resources")
        self.assertEqual(len(collapsar.resources), 0)

    def test_register_resources_nonexistent_dir(self):
        collapsar = self._make_collapsar()
        collapsar.register_resources("nonexistent/path")
        self.assertEqual(len(collapsar.resources), 0)

    def test_get_resource_by_urikey(self):
        with open(os.path.join(self.resources_dir, "TestResource.py"), "w") as f:
            f.write(RESOURCE_FILE)
        collapsar = self._make_collapsar()
        collapsar.register_resources("app/collapsar/resources")
        resource = collapsar.get_resource("dummymodel")
        self.assertIsNotNone(resource)

    def test_get_resource_invalid_urikey(self):
        with open(os.path.join(self.resources_dir, "TestResource.py"), "w") as f:
            f.write(RESOURCE_FILE)
        collapsar = self._make_collapsar()
        collapsar.register_resources("app/collapsar/resources")
        resource = collapsar.get_resource("nonexistent")
        self.assertIsNone(resource)

    def test_register_resources_skips_init(self):
        with open(os.path.join(self.resources_dir, "TestResource.py"), "w") as f:
            f.write(RESOURCE_FILE)
        collapsar = self._make_collapsar()
        collapsar.register_resources("app/collapsar/resources")
        urikeys = [r["urikey"] for r in collapsar.resources]
        for uk in urikeys:
            self.assertNotIn("__init__", uk)

    def test_register_resources_multiple_files(self):
        with open(os.path.join(self.resources_dir, "First.py"), "w") as f:
            f.write(RESOURCE_FILE)
        with open(os.path.join(self.resources_dir, "Second.py"), "w") as f:
            f.write(RESOURCE_FILE_2)
        collapsar = self._make_collapsar()
        collapsar.register_resources("app/collapsar/resources")
        self.assertGreaterEqual(len(collapsar.resources), 2)

    def test_resources_contain_urikey_and_resource(self):
        with open(os.path.join(self.resources_dir, "TestResource.py"), "w") as f:
            f.write(RESOURCE_FILE)
        collapsar = self._make_collapsar()
        collapsar.register_resources("app/collapsar/resources")
        for entry in collapsar.resources:
            self.assertIn("urikey", entry)
            self.assertIn("resource", entry)
