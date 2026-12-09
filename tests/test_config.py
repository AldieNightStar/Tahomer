import json

from tahomer.config import MAX_RECENT_PROJECTS, Config, ConfigStore
from tests.support import TempDirTestCase

DEFAULTS = Config(kritaPath="krita", inkscapePath="inkscape")


class ConfigTest(TempDirTestCase):
    def makeStore(self) -> ConfigStore:
        return ConfigStore(self.root / "config.json", DEFAULTS)

    def test_missingFileIsGeneratedWithDefaults(self) -> None:
        store = self.makeStore()
        self.assertEqual(store.load(), DEFAULTS)
        self.assertTrue(store.path.exists())

    def test_saveAndLoadRoundTrip(self) -> None:
        store = self.makeStore()
        changed = DEFAULTS.withExportFolder("out").withRecentProject("p1")
        store.save(changed)
        self.assertEqual(store.load(), changed)

    def test_missingKeysFallBackToDefaults(self) -> None:
        store = self.makeStore()
        store.path.write_text(json.dumps({"exportFolder": "x"}))
        loaded = store.load()
        self.assertEqual(loaded.exportFolder, "x")
        self.assertEqual(loaded.kritaPath, DEFAULTS.kritaPath)
        self.assertEqual(loaded.pageSize, DEFAULTS.pageSize)

    def test_unknownKeysFromOlderVersionsAreIgnored(self) -> None:
        store = self.makeStore()
        store.path.write_text(json.dumps({"categoryRules": [], "defaultCategory": "Frames"}))
        self.assertEqual(store.load(), DEFAULTS)

    def test_invalidJsonIsPropagated(self) -> None:
        store = self.makeStore()
        store.path.write_text("{")
        with self.assertRaises(ValueError):
            store.load()

    def test_recentProjectMovesToFront(self) -> None:
        config = DEFAULTS.withRecentProject("a").withRecentProject("b").withRecentProject("a")
        self.assertEqual(config.recentProjects, ("a", "b"))

    def test_recentProjectsAreLimited(self) -> None:
        config = DEFAULTS
        for index in range(MAX_RECENT_PROJECTS + 5):
            config = config.withRecentProject(str(index))
        self.assertEqual(len(config.recentProjects), MAX_RECENT_PROJECTS)
    def test_inkscapePathIsStored(self) -> None:
        store = self.makeStore()
        store.save(DEFAULTS.withInkscapePath("C:/Ink/inkscape.exe"))
        self.assertEqual(store.load().inkscapePath, "C:/Ink/inkscape.exe")

    def test_kritaPathIsStored(self) -> None:
        store = self.makeStore()
        store.save(DEFAULTS.withKritaPath("C:/Krita/krita.exe"))
        self.assertEqual(store.load().kritaPath, "C:/Krita/krita.exe")

    def test_earlierEditorCommandWithKritaIsKept(self) -> None:
        store = self.makeStore()
        store.path.write_text(json.dumps({"editorCommand": ["C:/Krita/krita.exe", "{file}"]}))
        self.assertEqual(store.load().kritaPath, "C:/Krita/krita.exe")

    def test_earlierEditorCommandWithOtherProgramIsIgnored(self) -> None:
        store = self.makeStore()
        store.path.write_text(json.dumps({"editorCommand": ["gimp", "{file}"]}))
        self.assertEqual(store.load().kritaPath, DEFAULTS.kritaPath)

    def test_missingInkscapePathFallsBackToDefault(self) -> None:
        store = self.makeStore()
        store.path.write_text(json.dumps({"editorCommand": ["x"]}))
        self.assertEqual(store.load().inkscapePath, DEFAULTS.inkscapePath)
