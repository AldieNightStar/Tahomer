from tahomer.config import Config, ConfigStore
from tahomer.double_click import DEFAULT_DOUBLE_CLICK, DoubleClickAction, parseDoubleClickAction
from tests.support import TempDirTestCase


class DoubleClickTest(TempDirTestCase):
    def test_everyActionIsParsedFromItsValue(self) -> None:
        for action in DoubleClickAction:
            self.assertIs(parseDoubleClickAction(action.value), action)

    def test_unknownValueFallsBackToDefault(self) -> None:
        self.assertIs(parseDoubleClickAction("nonsense"), DEFAULT_DOUBLE_CLICK)

    def test_earlierValueSvgMeansInkscape(self) -> None:
        self.assertIs(parseDoubleClickAction("svg"), DoubleClickAction.INKSCAPE)

    def test_earlierValueEditorMeansKrita(self) -> None:
        self.assertIs(parseDoubleClickAction("editor"), DoubleClickAction.KRITA)

    def test_configDefaultsToKrita(self) -> None:
        self.assertIs(Config().doubleClick, DoubleClickAction.KRITA)

    def test_choiceIsStoredInConfig(self) -> None:
        store = ConfigStore(self.root / "config.json", Config())
        store.save(Config().withDoubleClickAction(DoubleClickAction.COPY_NAME))
        self.assertIs(store.load().doubleClick, DoubleClickAction.COPY_NAME)

    def test_invalidStoredValueFallsBackToDefault(self) -> None:
        store = ConfigStore(self.root / "config.json", Config())
        store.path.write_text('{"doubleClickAction": "nonsense"}', encoding="utf-8")
        self.assertIs(store.load().doubleClick, DEFAULT_DOUBLE_CLICK)
