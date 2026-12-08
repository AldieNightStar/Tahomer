import tkinter as tk
from collections.abc import Callable, Sequence
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from tahomer.aliases import Result
from tahomer.config import Config, ConfigStore
from tahomer.editor import FILE_PLACEHOLDER, SVG_NOT_CONFIGURED_MESSAGE, ExternalEditor
from tahomer.library import FrameFile
from tahomer.session import ProjectSession
from tahomer.svg_renderer import SvgRenderer
from tahomer.svg_workflow import SvgWorkflow
from tahomer.thumbnails import ThumbnailCache
from tahomer.ui.project_view import ProjectView, ProjectViewActions
from tahomer.ui.start_view import StartView

WINDOW_TITLE = "Tahomer"
WINDOW_SIZE = "1000x680"
STATUS_PADDING = 4
DELETE_TITLE = "Delete file"


class TahomerApp:
    def __init__(self, store: ConfigStore) -> None:
        self._store = store
        self._config = store.load()
        self._window = tk.Tk()
        self._status = tk.StringVar()
        self._view: ttk.Frame | None = None
        self._buildWindow()

    def run(self, initialProject: Path | None = None) -> None:
        if initialProject is None:
            self._showStart()
        else:
            self._openProject(initialProject)
        self._window.mainloop()

    def _buildWindow(self) -> None:
        self._window.title(WINDOW_TITLE)
        self._window.geometry(WINDOW_SIZE)
        self._buildMenu()
        ttk.Label(self._window, textvariable=self._status, padding=STATUS_PADDING).pack(
            side="bottom", fill="x"
        )
        self._window.bind("<FocusIn>", self._onFocusIn)

    def _buildMenu(self) -> None:
        menu = tk.Menu(self._window)
        fileMenu = tk.Menu(menu, tearoff=False)
        fileMenu.add_command(label="Open project folder...", command=self._browseProject)
        fileMenu.add_command(label="Recent projects", command=self._showStart)
        fileMenu.add_command(label="Set editor...", command=self._chooseEditor)
        fileMenu.add_command(label="Set SVG editor...", command=self._chooseSvgEditor)
        fileMenu.add_command(label="Show config location", command=self._showConfigPath)
        fileMenu.add_separator()
        fileMenu.add_command(label="Quit", command=self._window.destroy)
        menu.add_cascade(label="File", menu=fileMenu)
        self._window.configure(menu=menu)

    def _showView(self, view: ttk.Frame) -> None:
        if self._view is not None:
            self._view.destroy()
        self._view = view
        view.pack(side="top", fill="both", expand=True)

    def _showStart(self) -> None:
        self._window.title(WINDOW_TITLE)
        self._showView(
            StartView(self._window, self._config.recentProjects, self._openProject, self._browseProject)
        )

    def _browseProject(self) -> None:
        folder = filedialog.askdirectory(title="Choose project folder", mustexist=True)
        if folder:
            self._openProject(folder)

    def _openProject(self, folder: str | Path) -> None:
        path = Path(folder).resolve()
        if not path.is_dir():
            self._say(f"Folder not found: {path}")
            return
        self._saveConfig(self._config.withRecentProject(str(path)))
        svg = SvgWorkflow(self._openInSvgEditor, self._renderSvg)
        session = ProjectSession(path, self._openInEditor, self._say, svg)
        self._window.title(f"{WINDOW_TITLE} - {path}")
        self._showView(self._buildProjectView(session))

    def _buildProjectView(self, session: ProjectSession) -> ProjectView:
        actions = ProjectViewActions(
            categories=session.categoryCounts,
            search=session.search,
            openText=session.openFrame,
            openFile=session.openFile,
            editSvg=session.editSvg,
            compileSvg=lambda frameFile: self._compileSvg(session, frameFile),
            deleteSvg=lambda frameFile: self._deleteSvg(session, frameFile),
            export=lambda files: self._exportFiles(session, files),
            delete=lambda frameFile: self._deleteFile(session, frameFile),
            refresh=session.refresh,
            back=self._showStart,
            say=self._say,
        )
        cache = ThumbnailCache(self._config.thumbnailSize)
        return ProjectView(
            self._window, cache, self._config.thumbnailSize, self._config.pageSize, actions
        )

    def _openInEditor(self, path: Path) -> Result:
        return ExternalEditor(self._config.editorCommand).open(path)

    def _openInSvgEditor(self, path: Path) -> Result:
        editor = ExternalEditor(
            self._config.svgEditorCommand, notConfiguredMessage=SVG_NOT_CONFIGURED_MESSAGE
        )
        return editor.open(path)

    def _renderSvg(self, svgPath: Path, pngPath: Path) -> Result:
        return SvgRenderer(self._config.svgEditorCommand).render(svgPath, pngPath)

    def _chooseEditor(self) -> None:
        self._chooseProgram("Choose editor program", Config.withEditorCommand)

    def _chooseSvgEditor(self) -> None:
        self._chooseProgram("Choose SVG editor program", Config.withSvgEditorCommand)

    def _chooseProgram(
        self, title: str, update: Callable[[Config, tuple[str, ...]], Config]
    ) -> None:
        program = filedialog.askopenfilename(title=title)
        if program:
            self._saveConfig(update(self._config, (program, FILE_PLACEHOLDER)))
            self._say(f"Editor set to {program}")

    def _compileSvg(self, session: ProjectSession, frameFile: FrameFile) -> None:
        if session.compileSvg(frameFile):
            self._refreshProjectView()

    def _exportFiles(self, session: ProjectSession, files: Sequence[FrameFile]) -> None:
        if len(files) == 0:
            self._say("Nothing to export")
            return
        initial = self._config.exportFolder or None
        folder = filedialog.askdirectory(title="Export PNGs to", initialdir=initial)
        if folder:
            session.export(files, folder)
            self._saveConfig(self._config.withExportFolder(folder))

    def _deleteFile(self, session: ProjectSession, frameFile: FrameFile) -> None:
        if not self._confirmDelete(frameFile.path.name):
            return
        deleted, message = session.deleteFile(frameFile)
        if deleted:
            self._refreshProjectView()
        self._say(message)

    def _deleteSvg(self, session: ProjectSession, frameFile: FrameFile) -> None:
        name = f"{frameFile.path.stem}.svg"
        if session.svgExists(frameFile) and not self._confirmDelete(name):
            return
        session.deleteSvg(frameFile)

    def _confirmDelete(self, name: str) -> bool:
        question = f"Delete {name} from disk? This cannot be undone."
        return messagebox.askyesno(DELETE_TITLE, question, parent=self._window)

    def _saveConfig(self, config: Config) -> None:
        self._config = config
        self._store.save(config)

    def _showConfigPath(self) -> None:
        self._say(f"Config file: {self._store.path}")

    def _say(self, text: str) -> None:
        self._status.set(text)

    def _onFocusIn(self, event: tk.Event) -> None:
        if event.widget is self._window:
            self._refreshProjectView()

    def _refreshProjectView(self) -> None:
        if isinstance(self._view, ProjectView):
            self._view.refresh()


def main(arguments: list[str], output: Callable[[str], object] = print) -> int:
    try:
        app = TahomerApp(ConfigStore())
    except (OSError, ValueError) as error:
        output(f"Cannot start: {error}")
        return 1
    app.run(Path(arguments[0]) if arguments else None)
    return 0
