import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QLabel, QPushButton, QFileDialog, QListWidget,
    QLineEdit, QPlainTextEdit, QSpinBox, QProgressBar,
    QMessageBox, QFrame, QScrollArea, QSizePolicy
)

from config import BASE_DIR


# ==========================================================
# MIDNIGHT LAVENDER & CHAMPAGNE THEME
# ==========================================================

def apply_dark_theme(app):
    app.setStyleSheet("""
        QMainWindow, QWidget {
            background-color: #111827;
            color: #F9FAFB;
            font-family: "Segoe UI";
            font-size: 13px;
        }

        QScrollArea {
            border: none;
            background: transparent;
        }

        /* ---------- Section cards ---------- */
        QFrame#card {
            background-color: #161F2E;
            border: 1px solid #263042;
            border-radius: 12px;
        }

        QLabel {
            color: #E5E7EB;
            background: transparent;
        }

        QLabel#appTitle {
            font-size: 26px;
            font-weight: bold;
            color: #D6C4A1;
        }

        QLabel#appSubtitle {
            color: #9CA3AF;
            font-size: 13px;
        }

        QLabel#sectionTitle {
            font-size: 15px;
            font-weight: 600;
            color: #D6C4A1;
        }

        QLabel#fieldLabel {
            color: #9CA3AF;
            font-size: 12px;
            font-weight: 600;
        }

        QLabel#hintLabel {
            color: #9CA3AF;
            font-size: 12px;
        }

        /* ---------- Inputs ---------- */
        QLineEdit, QPlainTextEdit, QListWidget, QSpinBox {
            background-color: #1F2937;
            color: #F9FAFB;
            border: 1px solid #374151;
            border-radius: 7px;
            padding: 8px;
            selection-background-color: #A78BFA;
        }

        QLineEdit:focus, QPlainTextEdit:focus,
        QListWidget:focus, QSpinBox:focus {
            border: 1px solid #A78BFA;
        }

        QLineEdit:disabled, QPlainTextEdit:disabled, QSpinBox:disabled {
            color: #777F91;
        }

        QSpinBox::up-button, QSpinBox::down-button {
            background-color: #374151;
            border: none;
            width: 20px;
        }

        QSpinBox::up-button:hover, QSpinBox::down-button:hover {
            background-color: #4B5563;
        }

        QListWidget::item {
            padding: 6px;
        }

        QListWidget::item:selected {
            background-color: #51416F;
            color: white;
        }

        /* ---------- Buttons ---------- */
        QPushButton {
            background-color: #303749;
            color: #F9FAFB;
            border: 1px solid #41475A;
            border-radius: 7px;
            padding: 9px 16px;
            font-weight: 600;
        }

        QPushButton:hover {
            background-color: #41475A;
            border-color: #A78BFA;
        }

        QPushButton:pressed {
            background-color: #6D55A5;
        }

        QPushButton:disabled {
            background-color: #252D3B;
            color: #777F91;
            border-color: #303849;
        }

        QPushButton#generateButton {
            background-color: #A78BFA;
            color: #171326;
            border: none;
            font-size: 15px;
            font-weight: bold;
            border-radius: 8px;
        }

        QPushButton#generateButton:hover {
            background-color: #B9A4FC;
        }

        QPushButton#generateButton:pressed {
            background-color: #8B5CF6;
            color: white;
        }

        QPushButton#generateButton:disabled {
            background-color: #4C4470;
            color: #A9A3C2;
        }

        QPushButton#downloadButton {
            background-color: #16A34A;
            color: white;
            border: none;
            font-size: 14px;
            font-weight: bold;
            border-radius: 8px;
        }

        QPushButton#downloadButton:hover {
            background-color: #15803D;
        }

        QPushButton#downloadButton:disabled {
            background-color: #1E2A38;
            color: #64748B;
            border: 1px solid #2C3A4B;
        }

        /* ---------- Progress ---------- */
        QProgressBar {
            background-color: #1F2937;
            color: #F9FAFB;
            border: 1px solid #374151;
            border-radius: 6px;
            text-align: center;
            min-height: 18px;
        }

        QProgressBar::chunk {
            background-color: #A78BFA;
            border-radius: 5px;
        }

        /* ---------- Scrollbars ---------- */
        QScrollBar:vertical {
            background: transparent;
            width: 10px;
            margin: 2px;
        }

        QScrollBar::handle:vertical {
            background: #55516A;
            border-radius: 4px;
            min-height: 25px;
        }

        QScrollBar::handle:vertical:hover {
            background: #A78BFA;
        }

        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
            height: 0px;
        }

        QMessageBox, QFileDialog {
            background-color: #1F2937;
            color: #F9FAFB;
        }

        QToolTip {
            background-color: #303749;
            color: #F9FAFB;
            border: 1px solid #A78BFA;
            padding: 5px;
        }
    """)


# ==========================================================
# BACKGROUND PIPELINE WORKER
# ==========================================================


class PipelineWorker(QThread):

    progress = Signal(int, str)
    log_message = Signal(str)
    succeeded = Signal(bytes, str)
    failed = Signal(str)

    def __init__(self, files, query, slides, audience, objective):
        super().__init__()

        self.files = files
        self.query = query
        self.slides = slides
        self.audience = audience
        self.objective = objective

    def run(self):

        workspace = None
        process_output = []

        try:
            # Create an isolated temporary workspace.
            workspace = Path(tempfile.mkdtemp(
                prefix="presentation_request_"
            ))

            input_dir = workspace / "input_ppts"
            output_dir = workspace / "output"

            input_dir.mkdir(parents=True)
            output_dir.mkdir(parents=True)

            # Copy uploaded PowerPoint files.
            for index, file in enumerate(self.files):

                source = Path(file)

                shutil.copy2(
                    source,
                    input_dir / f"{index}_{source.name}"
                )

            self.log_message.emit(
                f"Loaded {len(self.files)} PowerPoint file(s)."
            )

                        
            # Select the appropriate runner.
            if getattr(sys, "frozen", False):

                # Locate the folder containing the desktop executable.
                app_dir = Path(sys.executable).resolve().parent

                # Windows uses .exe; macOS and Linux do not.
                if sys.platform == "win32":
                    runner_name = "pipeline_runner.exe"
                else:
                    runner_name = "pipeline_runner"

                runner_path = (
                    app_dir
                    / "pipeline_runner"
                    / runner_name
                )

                if not runner_path.exists():
                    raise FileNotFoundError(
                        f"Pipeline runner not found: {runner_path}"
                    )

                command = [str(runner_path)]

            else:

                # Development mode: run the Python script directly.
                runner_path = BASE_DIR / "pipeline_runner.py"

                command = [
                    sys.executable,
                    "-u",
                    str(runner_path)
                ]

            command.extend([
                "--workspace", str(workspace),
                "--query", self.query,
                "--slides", str(self.slides),
                "--audience", self.audience,
                "--objective", self.objective
            ])

            env = os.environ.copy()
            env["PRESENTATIONMAKER_WORKSPACE"] = str(workspace)

            self.log_message.emit(
                "\nStarting pipeline runner..."
            )

            # Run the pipeline and capture its output.
            creation_flags = 0

            if sys.platform == "win32":
                creation_flags = subprocess.CREATE_NO_WINDOW

            process = subprocess.Popen(
                command,
                cwd=str(workspace),
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                bufsize=1,
                creationflags=creation_flags
            )
            generated_path = None

            for raw_line in process.stdout:

                line = raw_line.rstrip()
                process_output.append(line)

                if line:
                    self.log_message.emit(line)

                # Read pipeline stage updates.
                if line.startswith("PIPELINE_STEP:"):

                    parts = line.split(":", 2)

                    if len(parts) == 3:
                        stage_number = int(parts[1])
                        stage_name = parts[2]

                        percentage = (stage_number - 1) * 20

                        self.progress.emit(
                            percentage,
                            stage_name
                        )

                elif line.startswith("PIPELINE_PROGRESS:"):

                    percentage = int(
                        line.split(":", 1)[1]
                    )

                    self.progress.emit(
                        percentage,
                        "Processing presentation..."
                    )

                elif line.startswith("OUTPUT_FILE="):

                    generated_path = Path(
                        line.split("=", 1)[1].strip()
                    )

            return_code = process.wait()

            if return_code != 0:
                raise RuntimeError(
                    "Pipeline execution failed:\n\n"
                    + "\n".join(process_output[-60:])
                )

            if generated_path is None:
                raise FileNotFoundError(
                    "The runner completed without returning "
                    "a generated PowerPoint path."
                )

            if not generated_path.is_file():
                raise FileNotFoundError(
                    f"Generated presentation not found: {generated_path}"
                )

            # Read the generated PPTX before removing workspace.
            file_data = generated_path.read_bytes()

            self.log_message.emit(
                f"\nPresentation ready: {generated_path.name}"
            )

            self.succeeded.emit(
                file_data,
                generated_path.name
            )

        except Exception as error:

            self.failed.emit(str(error))

        finally:

            if workspace and workspace.exists():
                shutil.rmtree(workspace, ignore_errors=True)

# ==========================================================
# UI HELPERS
# ==========================================================

def make_card(title):
    """Create a rounded section card with a title; returns (card, layout)."""
    card = QFrame()
    card.setObjectName("card")
    card_layout = QVBoxLayout(card)
    card_layout.setContentsMargins(18, 16, 18, 18)
    card_layout.setSpacing(10)

    heading = QLabel(title)
    heading.setObjectName("sectionTitle")
    card_layout.addWidget(heading)
    return card, card_layout


def field_label(text):
    label = QLabel(text)
    label.setObjectName("fieldLabel")
    return label


# ==========================================================
# MAIN DESKTOP WINDOW
# ==========================================================

class PresentationMakerWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PresentationMaker")
        self.resize(920, 860)
        self.setMinimumSize(720, 600)

        self.selected_files = []
        self.worker = None
        self.generated_file_data = None
        self.generated_file_name = None

        self.build_ui()

    def build_ui(self):
        # A scroll area keeps every widget at its natural size,
        # so nothing overlaps or gets squashed on smaller windows.
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setCentralWidget(scroll)

        content = QWidget()
        scroll.setWidget(content)

        layout = QVBoxLayout(content)
        layout.setContentsMargins(28, 22, 28, 24)
        layout.setSpacing(16)

        # ---------- Header ----------
        header = QVBoxLayout()
        header.setSpacing(4)

        title = QLabel("PresentationMaker")
        title.setObjectName("appTitle")
        header.addWidget(title)

        subtitle = QLabel(
            "Generate presentations from your PowerPoint knowledge base."
        )
        subtitle.setObjectName("appSubtitle")
        header.addWidget(subtitle)

        layout.addLayout(header)

        # ---------- 1. Upload presentations ----------
        upload_card, upload_layout = make_card("1. Upload presentations")

        file_row = QHBoxLayout()
        file_row.setSpacing(10)

        self.upload_button = QPushButton("Choose PPTX files")
        self.upload_button.clicked.connect(self.choose_files)

        self.remove_button = QPushButton("Remove selected")
        self.remove_button.clicked.connect(self.remove_file)

        file_row.addWidget(self.upload_button)
        file_row.addWidget(self.remove_button)
        file_row.addStretch()
        upload_layout.addLayout(file_row)

        self.file_list = QListWidget()
        self.file_list.setMinimumHeight(110)
        self.file_list.setMaximumHeight(140)
        upload_layout.addWidget(self.file_list)

        self.file_count = QLabel("No files selected.")
        self.file_count.setObjectName("hintLabel")
        upload_layout.addWidget(self.file_count)

        layout.addWidget(upload_card)

        # ---------- 2. Presentation requirements ----------
        req_card, req_layout = make_card("2. Presentation requirements")

        req_layout.addWidget(field_label("Topic / request"))
        self.query_input = QPlainTextEdit()
        self.query_input.setPlaceholderText(
            "What presentation would you like to create?"
        )
        self.query_input.setMinimumHeight(90)
        self.query_input.setMaximumHeight(120)
        req_layout.addWidget(self.query_input)

        req_layout.addSpacing(6)

        # Slide count + target audience side by side
        grid = QGridLayout()
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(6)

        self.slide_input = QSpinBox()
        self.slide_input.setRange(1, 20)
        self.slide_input.setValue(10)
        self.slide_input.setMinimumHeight(40)

        self.audience_input = QLineEdit("General audience")
        self.audience_input.setMinimumHeight(40)

        grid.addWidget(field_label("Number of slides"), 0, 0)
        grid.addWidget(field_label("Target audience"), 0, 1)
        grid.addWidget(self.slide_input, 1, 0)
        grid.addWidget(self.audience_input, 1, 1)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 2)
        req_layout.addLayout(grid)

        req_layout.addSpacing(6)

        req_layout.addWidget(field_label("Presentation objective"))
        self.objective_input = QLineEdit("Explain the requested topic clearly")
        self.objective_input.setMinimumHeight(40)
        req_layout.addWidget(self.objective_input)

        layout.addWidget(req_card)

        # ---------- Actions ----------
        actions = QHBoxLayout()
        actions.setSpacing(12)

        self.generate_button = QPushButton("Generate Presentation")
        self.generate_button.setObjectName("generateButton")
        self.generate_button.setMinimumHeight(48)
        self.generate_button.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Fixed
        )
        self.generate_button.clicked.connect(self.start_generation)

        # Download button - disabled until generation succeeds
        self.download_button = QPushButton("Download Presentation")
        self.download_button.setObjectName("downloadButton")
        self.download_button.setMinimumHeight(48)
        self.download_button.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Fixed
        )
        self.download_button.setEnabled(False)
        self.download_button.clicked.connect(self.download_presentation)

        actions.addWidget(self.generate_button, 3)
        actions.addWidget(self.download_button, 2)
        layout.addLayout(actions)

        # ---------- Progress & log ----------
        progress_card, progress_layout = make_card("Progress")

        self.status_label = QLabel("Ready")
        self.status_label.setObjectName("hintLabel")
        progress_layout.addWidget(self.status_label)

        self.progress = QProgressBar()
        self.progress.setValue(0)
        progress_layout.addWidget(self.progress)

        progress_layout.addSpacing(4)
        progress_layout.addWidget(field_label("Generation log"))

        self.log_box = QPlainTextEdit()
        self.log_box.setReadOnly(True)
        self.log_box.setMinimumHeight(150)
        progress_layout.addWidget(self.log_box)

        layout.addWidget(progress_card)
        layout.addStretch()

    # ------------------------------------------------------
    # FILE SELECTION
    # ------------------------------------------------------

    def choose_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Select PowerPoint files",
            str(Path.home()),
            "PowerPoint files (*.pptx)",
        )

        existing = set(self.selected_files)
        for file in files:
            file = str(Path(file).resolve())
            if file not in existing:
                self.selected_files.append(file)
                self.file_list.addItem(Path(file).name)
                existing.add(file)

        self.update_file_count()

    def remove_file(self):
        index = self.file_list.currentRow()
        if index >= 0:
            self.file_list.takeItem(index)
            self.selected_files.pop(index)
        self.update_file_count()

    def update_file_count(self):
        count = len(self.selected_files)
        self.file_count.setText(
            f"{count} file(s) selected." if count else "No files selected."
        )

    # ------------------------------------------------------
    # GENERATION
    # ------------------------------------------------------

    def start_generation(self):
        query = self.query_input.toPlainText().strip()

        if not self.selected_files:
            QMessageBox.warning(
                self, "Missing files",
                "Please upload at least one PPTX file.",
            )
            return

        if not query:
            QMessageBox.warning(
                self, "Missing topic",
                "Please enter a presentation topic.",
            )
            return

        self.set_running(True)
        self.progress.setValue(0)
        self.log_box.clear()
        self.status_label.setText("Starting pipeline...")

        self.worker = PipelineWorker(
            self.selected_files,
            query,
            self.slide_input.value(),
            self.audience_input.text().strip() or "General audience",
            self.objective_input.text().strip()
            or "Explain the requested topic clearly",
        )
        self.worker.progress.connect(self.update_progress)
        self.worker.log_message.connect(self.append_log)
        self.worker.succeeded.connect(self.generation_succeeded)
        self.worker.failed.connect(self.generation_failed)
        self.worker.start()

    def update_progress(self, value, message):
        self.progress.setValue(value)
        self.status_label.setText(message)

    def append_log(self, message):
        self.log_box.appendPlainText(message.rstrip())

    def set_running(self, running):
        for widget in [
            self.upload_button,
            self.remove_button,
            self.generate_button,
            self.download_button,
            self.slide_input,
            self.query_input,
            self.audience_input,
            self.objective_input,
        ]:
            widget.setDisabled(running)

        self.generate_button.setText(
            "Generating..." if running else "Generate Presentation"
        )

    # ------------------------------------------------------
    # GENERATION RESULT
    # ------------------------------------------------------

    def generation_succeeded(self, file_data, filename):
        self.set_running(False)
        self.progress.setValue(100)
        self.status_label.setText("Presentation generated successfully!")

        # Store the generated PPTX in memory and enable download.
        self.generated_file_data = file_data
        self.generated_file_name = filename
        self.download_button.setEnabled(True)

        self.append_log(f"\nPresentation ready: {filename}")

        QMessageBox.information(
            self,
            "Generation successful",
            "Your presentation is ready!\n\n"
            "Click 'Download Presentation' to save it.",
        )
        self.worker = None

    def generation_failed(self, error):
        self.set_running(False)
        # Keep a previous successful result downloadable.
        self.download_button.setEnabled(self.generated_file_data is not None)
        self.status_label.setText("Generation failed.")
        self.append_log(f"\nERROR:\n{error}")

        QMessageBox.critical(self, "Generation failed", error)
        self.worker = None

    def download_presentation(self):
        if not self.generated_file_data:
            return

        save_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save your presentation",
            str(Path.home() / self.generated_file_name),
            "PowerPoint presentation (*.pptx)",
        )
        if not save_path:
            return

        if not save_path.lower().endswith(".pptx"):
            save_path += ".pptx"

        try:
            Path(save_path).write_bytes(self.generated_file_data)
            self.append_log(f"\nPresentation saved to: {save_path}")
            QMessageBox.information(
                self,
                "Download successful",
                f"Presentation saved successfully!\n\n{save_path}",
            )
        except OSError as error:
            QMessageBox.critical(self, "Download failed", str(error))


# ==========================================================
# APPLICATION ENTRY POINT
# ==========================================================

if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Apply the Midnight Lavender & Champagne theme.
    apply_dark_theme(app)

    window = PresentationMakerWindow()
    window.show()
    sys.exit(app.exec())