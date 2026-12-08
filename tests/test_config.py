import json

from tahomer.config import MAX_RECENT_PROJECTS, Config, ConfigStore
from tests.support import TempDirTestCase

DEFAULTS = Config(editorCommand=("editor", "{file}"), svgEditorCommand=("svgeditor", "{file}"))


class ConfigTest(TempDirTestCase):
    def makeStore(self):
        return ConfigStore(self.root / "config.json", DEFAULTS)

    def test_missingFileIsGeneratedWithDefaults(self):
        store = self.makeStore()
        self.assertEqual(store.load(), DEFAULTS)
        self.assertTrue(store.path.exists())

    def test_saveAndLoadRoundTrip(self):
        store = self.makeStore()
        changed = DEFAULTS.withExportFolder("out").withRecentProject("p1")
        store.save(changed)
        self.assertEqual(store.load(), changed)

    def test_missingKeysFallBackToDefaults(self):
        store = self.makeStore()
        store.path.write_text(json.dumps({"exportFolder": "x"}))
        loaded = store.load()
        self.assertEqual(loaded.exportFolder, "x")
        self.assertEqual(loaded.editorCommand, DEFAULTS.editorCommand)
        self.assertEqual(loaded.pageSize, DEFAULTS.pageSize)

    def test_unknownKeysFromOlderVersionsAreIgnored(self):
        store = self.makeStore()
        store.path.write_text(json.dumps({"categoryRules": [], "defaultCategory": "Frames"}))
        self.assertEqual(store.load(), DEFAULTS)

    def test_invalidJsonIsPropagated(self):
        store = self.makeStore()
        store.path.write_text("{")
        with self.assertRaises(ValueError):
            store.load()

    def test_recentProjectMovesToFront(self):
        config = DEFAULTS.withRecentProject("a").withRecentProject("b").withRecentProject("a")
        self.assertEqual(config.recentProjects, ("a", "b"))

    def test_recentProjectsAreLimited(self):
        config = DEFAULTS
        for index in range(MAX_RECENT_PROJECTS + 5):
            config = config.withRecentProject(str(index))
        self.assertEqual(len(config.recentProjects), MAX_RECENT_PROJECTS)
    def test_svgEditorCommandIsStored(self):
        store = self.makeStore()
        store.save(DEFAULTS.withSvgEditorCommand(("ink", "{file}")))
        self.assertEqual(store.load().svgEditorCommand, ("ink", "{file}"))

    def test_missingSvgEditorFallsBackToDefault(self):
        store = self.makeStore()
        store.path.write_text(json.dumps({"editorCommand": ["x"]}))
        self.assertEqual(store.load().svgEditorCommand, DEFAULTS.svgEditorCommand)
