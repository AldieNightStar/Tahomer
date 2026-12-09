import tkinter as tk
from collections.abc import Callable, Sequence
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from tahomer.aliases import Result
from tahomer.config import Config, ConfigStore, defaultKritaResourceFolder
from tahomer.double_click import DOUBLE_CLICK_LABELS, DoubleClickAction, parseDoubleClickAction
from tahomer.editor import (
    INKSCAPE_NOT_CONFIGURED_MESSAGE,
    KRITA_NOT_CONFIGURED_MESSAGE,
    ExternalEditor,
    isInkscape,
    isKrita,
    programCommand,
)
from tahomer.kra import KRA_SUFFIX
from tahomer.kra_creator import KraCreator
from tahomer.kra_workflow import KraWorkflow
from tahomer.library import FrameFile
from tahomer.session import ProjectSession
from tahomer.svg import SVG_SUFFIX
from tahomer.svg_renderer import SvgRenderer
from tahomer.svg_workflow import SvgWorkflow
from tahomer.thumbnails import ThumbnailCache
from tahomer.ui.list_dialog import askConfirmList
from tahomer.ui.project_view import ProjectView, ProjectViewActions
from tahomer.ui.start_view import StartView

WINDOW_TITLE = "Tahomer"
WINDOW_SIZE = "1000x680"
STATUS_PADDING = 4
DELETE_TITLE = "Delete file"
CONFIG_TITLE = "Config location"
CONFIG_MESSAGE = "{path}\n\nThe path was copied to the clipboard."
CLEAN_TITLE = "Clean unused PNGs"
CLEAN_NEEDS_PROJECT = "Open a project first"
NOTHING_TO_CLEAN = "Nothing to clean: every PNG is used by a scene"
CLEAN_MESSAGE = (
    "These {count} PNG files are not used by any scene and will be deleted, together with "
    "their SVGs and KRAs. This cannot be undone.\n\nSave your scenes in Tahoma2D first: frames used only "
    "by unsaved changes would be listed here."
)
CHOOSE_PROGRAM_TITLE = "Choose the {name} program ({program})"
NOT_PROGRAM_MESSAGE = "That is not {name}. Choose the {program} program."
PROGRAM_SET_MESSAGE = "{name} set to {path}"
KRITA_NAME = "Krita"
INKSCAPE_NAME = "Inkscape"


class TahomerApp:
    def __init__(self, store: ConfigStore) -> None:
        self._store = store
        self._config = store.load()
        self._window = tk.Tk()
        self._status = tk.StringVar()
        self._doubleClick = tk.StringVar(value=self._config.doubleClick.value)
        self._view: ttk.Frame | None = None
        self._session: ProjectSession | None = None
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
        fileMenu.add_command(label="Clean...", command=self._cleanProject)
        fileMenu.add_command(label="Set Krita...", command=self._chooseKrita)
        fileMenu.add_command(label="Set Inkscape...", command=self._chooseInkscape)
        fileMenu.add_cascade(label="Double-click action", menu=self._buildDoubleClickMenu(fileMenu))
        fileMenu.add_command(label="Show config location", command=self._showConfigPath)
        fileMenu.add_separator()
        fileMenu.add_command(label="Quit", command=self._window.destroy)
        menu.add_cascade(label="File", menu=fileMenu)
        self._window.configure(menu=menu)

    def _buildDoubleClickMenu(self, parent: tk.Menu) -> tk.Menu:
        menu = tk.Menu(parent, tearoff=False)
        for action in DoubleClickAction:
            menu.add_radiobutton(
                label=DOUBLE_CLICK_LABELS[action],
                variable=self._doubleClick,
                value=action.value,
                command=self._chooseDoubleClick,
            )
        return menu

    def _chooseDoubleClick(self) -> None:
        action = parseDoubleClickAction(self._doubleClick.get())
        self._saveConfig(self._config.withDoubleClickAction(action))
        self._say(f"Double-click: {DOUBLE_CLICK_LABELS[action]}")

    def _showView(self, view: ttk.Frame) -> None:
        if self._view is not None:
            self._view.destroy()
        self._view = view
        view.pack(side="top", fill="both", expand=True)

    def _showStart(self) -> None:
        self._session = None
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
        svg = SvgWorkflow(self._openInInkscape, self._renderSvg)
        kra = KraWorkflow(self._openInKrita, self._createKra)
        session = ProjectSession(path, self._say, svg, kra)
        self._session = session
        self._window.title(f"{WINDOW_TITLE} - {path}")
        self._showView(self._buildProjectView(session))

    def _buildProjectView(self, session: ProjectSession) -> ProjectView:
        actions = ProjectViewActions(
            categories=session.categoryCounts,
            search=session.search,
            openText=session.openFrame,
            editKra=session.editKra,
            doubleClickAction=lambda: self._config.doubleClick,
            compileKra=lambda frameFile: self._compileAndRefresh(session.compileKra, frameFile),
            deleteKra=lambda frameFile: self._deleteKra(session, frameFile),
            editSvg=session.editSvg,
            compileSvg=lambda frameFile: self._compileAndRefresh(session.compileSvg, frameFile),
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

    def _openInKrita(self, path: Path) -> Result:
        command = programCommand(self._config.kritaPath)
        return ExternalEditor(command, KRITA_NOT_CONFIGURED_MESSAGE).open(path)

    def _createKra(self, pngPath: Path, kraPath: Path) -> Result:
        self._say(f"Creating {kraPath.name} with Krita...")
        self._window.update_idletasks()
        creator = KraCreator(self._config.kritaPath, defaultKritaResourceFolder())
        return creator.create(pngPath, kraPath)

    def _openInInkscape(self, path: Path) -> Result:
        command = programCommand(self._config.inkscapePath)
        return ExternalEditor(command, INKSCAPE_NOT_CONFIGURED_MESSAGE).open(path)

    def _renderSvg(self, svgPath: Path, pngPath: Path) -> Result:
        return SvgRenderer(self._config.inkscapePath).render(svgPath, pngPath)

    def _chooseKrita(self) -> None:
        self._chooseProgram(KRITA_NAME, "krita", isKrita, self._config.withKritaPath)

    def _chooseInkscape(self) -> None:
        self._chooseProgram(INKSCAPE_NAME, "inkscape", isInkscape, self._config.withInkscapePath)

    def _chooseProgram(
        self,
        name: str,
        program: str,
        matches: Callable[[str], bool],
        withPath: Callable[[str], Config],
    ) -> None:
        path = filedialog.askopenfilename(
            title=CHOOSE_PROGRAM_TITLE.format(name=name, program=program)
        )
        if not path:
            return
        if not matches(path):
            self._say(NOT_PROGRAM_MESSAGE.format(name=name, program=program))
            return
        self._saveConfig(withPath(path))
        self._say(PROGRAM_SET_MESSAGE.format(name=name, path=path))

    def _compileAndRefresh(
        self, compile: Callable[[FrameFile], bool], frameFile: FrameFile
    ) -> None:
        if compile(frameFile):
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
        if not self._confirmDelete(", ".join(session.fileNames(frameFile))):
            return
        deleted, message = session.deleteFile(frameFile)
        if deleted:
            self._refreshProjectView()
        self._say(message)

    def _cleanProject(self) -> None:
        session = self._session
        if session is None:
            self._say(CLEAN_NEEDS_PROJECT)
            return
        plan = session.planCleanup()
        if plan.problem != "":
            messagebox.showwarning(CLEAN_TITLE, plan.problem, parent=self._window)
            self._say(plan.problem)
        elif len(plan.files) == 0:
            self._say(NOTHING_TO_CLEAN)
        elif self._confirmClean(session, plan.files):
            self._runClean(session, plan.files)

    def _confirmClean(self, session: ProjectSession, files: Sequence[FrameFile]) -> bool:
        lines: list[str] = []
        for frameFile in files:
            lines.append(session.cleanupLabel(frameFile))
        message = CLEAN_MESSAGE.format(count=len(files))
        return askConfirmList(self._window, CLEAN_TITLE, message, lines, "Delete all")

    def _runClean(self, session: ProjectSession, files: Sequence[FrameFile]) -> None:
        deleted, failures = session.cleanUp(files)
        self._refreshProjectView()
        if len(failures) == 0:
            self._say(f"Cleaned {deleted} unused PNG files")
        else:
            self._say(f"Cleaned {deleted}; {len(failures)} failed, first: {failures[0]}")

    def _deleteSvg(self, session: ProjectSession, frameFile: FrameFile) -> None:
        self._deleteSidecar(frameFile, SVG_SUFFIX, session.svgExists, session.deleteSvg)

    def _deleteKra(self, session: ProjectSession, frameFile: FrameFile) -> None:
        self._deleteSidecar(frameFile, KRA_SUFFIX, session.kraExists, session.deleteKra)

    def _deleteSidecar(
        self,
        frameFile: FrameFile,
        suffix: str,
        exists: Callable[[FrameFile], bool],
        delete: Callable[[FrameFile], bool],
    ) -> None:
        name = f"{frameFile.path.stem}{suffix}"
        if exists(frameFile) and not self._confirmDelete(name):
            return
        delete(frameFile)

    def _confirmDelete(self, name: str) -> bool:
        question = f"Delete {name} from disk? This cannot be undone."
        return messagebox.askyesno(DELETE_TITLE, question, parent=self._window)

    def _saveConfig(self, config: Config) -> None:
        self._config = config
        self._store.save(config)

    def _showConfigPath(self) -> None:
        text = str(self._store.path)
        self._window.clipboard_clear()
        self._window.clipboard_append(text)
        messagebox.showinfo(CONFIG_TITLE, CONFIG_MESSAGE.format(path=text), parent=self._window)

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
