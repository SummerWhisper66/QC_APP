import os
import sys
from openpyxl import Workbook
from PIL import Image
from openpyxl.utils import get_column_letter
from openpyxl.drawing.image import Image as XLImage
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QProgressBar, QMessageBox, QComboBox, QHBoxLayout, QFileDialog, QCheckBox
)
from PyQt5.QtGui import QPixmap, QIcon, QPalette, QBrush, QPainter
from PyQt5.QtCore import Qt

# 多语言支持
LANG = {
    "en": {
        "title": "Picture to Excel Program",
        "image_path": "Image file path:",
        "output_path": "Generated target Excel path:",
        "image_width": "Target Image Width:",
        "image_height": "Target Image Height:",
        "cell_image_width": "Inserted Cell Image Width (cm):",
        "cell_image_height": "Inserted Cell Image Height (cm):",
        "use_compressed_path": "Use Compressed Save Path",
        "compressed_path": "Compressed Images Save Path:",
        "start": "Start Generating",
        "complete": "Task Completed",
        "error": "Error",
        "invalid_path": "Invalid folder path!",
        "language": "Language",
        "browse": "Browse"
    },
    "zh": {
        "title": "图片转Excel程序",
        "image_path": "图片文件路径：",
        "output_path": "生成的目标Excel路径：",
        "image_width": "目标图片宽度：",
        "image_height": "目标图片高度：",
        "cell_image_width": "插入单元格图片宽度（cm）：",
        "cell_image_height": "插入单元格图片高度（cm）：",
        "use_compressed_path": "使用压缩保存路径",
        "compressed_path": "压缩图片保存路径：",
        "start": "开始生成",
        "complete": "任务完成",
        "error": "错误",
        "invalid_path": "文件夹路径无效！",
        "language": "语言",
        "browse": "浏览"
    }
}


class ImportingPicturesIntoExcelApp(QWidget):
    def __init__(self):
        super().__init__()
        self.current_language = "zh"
        # 设置窗口图标、大小
        self.resize(500, 300)
        self.setWindowIcon(QIcon('./icon/00002.png'))  # 设置图标
        # 加载背景图片
        self.background_pixmap = QPixmap("./Pictures/00006-1155431150.png")
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle(LANG[self.current_language]["title"])

        self.language_label = QLabel(LANG[self.current_language]["language"])
        self.language_selector = QComboBox(self)
        self.language_selector.addItems(["中文", "English"])
        self.language_selector.currentIndexChanged.connect(self.change_language)

        self.account_label = QLabel(LANG[self.current_language]["image_path"])
        self.account_input = QLineEdit(self)
        self.account_browse = QPushButton(LANG[self.current_language]["browse"], self)
        self.account_browse.clicked.connect(self.browse_image_folder)

        self.password_label = QLabel(LANG[self.current_language]["output_path"])
        self.password_input = QLineEdit(self)
        self.password_browse = QPushButton(LANG[self.current_language]["browse"], self)
        self.password_browse.clicked.connect(self.browse_output_folder)

        self.image_width_label = QLabel(LANG[self.current_language]["image_width"])
        self.image_width_input = QLineEdit(self)
        self.image_width_input.setPlaceholderText("2000")

        self.image_height_label = QLabel(LANG[self.current_language]["image_height"])
        self.image_height_input = QLineEdit(self)
        self.image_height_input.setPlaceholderText("1500")

        self.cell_image_width_label = QLabel(LANG[self.current_language]["cell_image_width"])
        self.cell_image_width_input = QLineEdit(self)
        self.cell_image_width_input.setPlaceholderText("9.13")

        self.cell_image_height_label = QLabel(LANG[self.current_language]["cell_image_height"])
        self.cell_image_height_input = QLineEdit(self)
        self.cell_image_height_input.setPlaceholderText("6.79")

        self.use_compressed_path_checkbox = QCheckBox(LANG[self.current_language]["use_compressed_path"], self)
        self.use_compressed_path_checkbox.stateChanged.connect(self.toggle_compressed_path)

        self.compressed_path_label = QLabel(LANG[self.current_language]["compressed_path"])
        self.compressed_path_input = QLineEdit(self)
        self.compressed_path_browse = QPushButton(LANG[self.current_language]["browse"], self)
        self.compressed_path_browse.clicked.connect(self.browse_compressed_folder)
        self.compressed_path_label.setEnabled(False)
        self.compressed_path_input.setEnabled(False)
        self.compressed_path_browse.setEnabled(False)

        self.save_button = QPushButton(LANG[self.current_language]["start"], self)
        self.save_button.clicked.connect(self.save_credentials)

        self.progress_bar = QProgressBar(self)
        self.progress_bar.setAlignment(Qt.AlignCenter)

        self.progress_label = QLabel("0%", self)

        layout = QVBoxLayout()
        layout.addWidget(self.language_label)
        layout.addWidget(self.language_selector)

        account_layout = QHBoxLayout()
        account_layout.addWidget(self.account_label)
        account_layout.addWidget(self.account_input)
        account_layout.addWidget(self.account_browse)
        layout.addLayout(account_layout)

        password_layout = QHBoxLayout()
        password_layout.addWidget(self.password_label)
        password_layout.addWidget(self.password_input)
        password_layout.addWidget(self.password_browse)
        layout.addLayout(password_layout)

        width_layout = QHBoxLayout()
        width_layout.addWidget(self.image_width_label)
        width_layout.addWidget(self.image_width_input)
        layout.addLayout(width_layout)

        height_layout = QHBoxLayout()
        height_layout.addWidget(self.image_height_label)
        height_layout.addWidget(self.image_height_input)
        layout.addLayout(height_layout)

        cell_width_layout = QHBoxLayout()
        cell_width_layout.addWidget(self.cell_image_width_label)
        cell_width_layout.addWidget(self.cell_image_width_input)
        layout.addLayout(cell_width_layout)

        cell_height_layout = QHBoxLayout()
        cell_height_layout.addWidget(self.cell_image_height_label)
        cell_height_layout.addWidget(self.cell_image_height_input)
        layout.addLayout(cell_height_layout)

        layout.addWidget(self.use_compressed_path_checkbox)

        compressed_layout = QHBoxLayout()
        compressed_layout.addWidget(self.compressed_path_label)
        compressed_layout.addWidget(self.compressed_path_input)
        compressed_layout.addWidget(self.compressed_path_browse)
        layout.addLayout(compressed_layout)

        progress_layout = QHBoxLayout()
        progress_layout.addWidget(self.progress_bar)
        progress_layout.addWidget(self.progress_label)
        layout.addLayout(progress_layout)

        layout.addWidget(self.save_button)

        # 版权信息
        copyright_label = QLabel("Copyright: MiemieY | 2025.01.13", self)
        copyright_label.setStyleSheet("color: white; font-size: 10pt;")
        copyright_label.setAlignment(Qt.AlignLeft | Qt.AlignBottom)
        layout.addWidget(copyright_label, alignment=Qt.AlignBottom)

        self.setLayout(layout)

    def change_language(self):
        self.current_language = "en" if self.language_selector.currentIndex() == 1 else "zh"
        self.update_ui_texts()

    def update_ui_texts(self):
        self.setWindowTitle(LANG[self.current_language]["title"])
        self.language_label.setText(LANG[self.current_language]["language"])
        self.account_label.setText(LANG[self.current_language]["image_path"])
        self.password_label.setText(LANG[self.current_language]["output_path"])
        self.image_width_label.setText(LANG[self.current_language]["image_width"])
        self.image_height_label.setText(LANG[self.current_language]["image_height"])
        self.cell_image_width_label.setText(LANG[self.current_language]["cell_image_width"])
        self.cell_image_height_label.setText(LANG[self.current_language]["cell_image_height"])
        self.compressed_path_label.setText(LANG[self.current_language]["compressed_path"])
        self.use_compressed_path_checkbox.setText(LANG[self.current_language]["use_compressed_path"])
        self.save_button.setText(LANG[self.current_language]["start"])
        self.account_browse.setText(LANG[self.current_language]["browse"])
        self.password_browse.setText(LANG[self.current_language]["browse"])
        self.compressed_path_browse.setText(LANG[self.current_language]["browse"])

    def browse_image_folder(self):
        folder = QFileDialog.getExistingDirectory(self, LANG[self.current_language]["image_path"], "./")
        if folder:
            self.account_input.setText(folder)

    def browse_output_folder(self):
        folder = QFileDialog.getExistingDirectory(self, LANG[self.current_language]["output_path"], "./")
        if folder:
            self.password_input.setText(folder)

    def browse_compressed_folder(self):
        folder = QFileDialog.getExistingDirectory(self, LANG[self.current_language]["compressed_path"], "./")
        if folder:
            self.compressed_path_input.setText(folder)

    def toggle_compressed_path(self, state):
        enabled = state == Qt.Checked
        self.compressed_path_label.setEnabled(enabled)
        self.compressed_path_input.setEnabled(enabled)
        self.compressed_path_browse.setEnabled(enabled)

    def save_credentials(self):
        image_folder = self.account_input.text()
        output_folder = self.password_input.text()
        use_compressed_path = self.use_compressed_path_checkbox.isChecked()
        compressed_folder = self.compressed_path_input.text() if use_compressed_path else image_folder
        try:
            max_width = int(self.image_width_input.text()) if self.image_width_input.text() else 2000
            max_height = int(self.image_height_input.text()) if self.image_height_input.text() else 1500
            cell_image_width = float(self.cell_image_width_input.text()) if self.cell_image_width_input.text() else 9.13
            cell_image_height = float(self.cell_image_height_input.text()) if self.cell_image_height_input.text() else 6.79
        except ValueError:
            QMessageBox.critical(self, LANG[self.current_language]["error"], "Invalid width or height values!")
            return

        if not os.path.isdir(image_folder) or not os.path.isdir(output_folder) or (use_compressed_path and not os.path.isdir(compressed_folder)):
            QMessageBox.critical(self, LANG[self.current_language]["error"], LANG[self.current_language]["invalid_path"])
            return

        try:
            def update_progress(value):
                self.progress_bar.setValue(value)
                self.progress_label.setText(f"{value}%")

            insert_images_to_excel(image_folder, output_folder, compressed_folder, max_width, max_height, cell_image_width, cell_image_height, update_progress)
            QMessageBox.information(self, LANG[self.current_language]["title"], LANG[self.current_language]["complete"])
        except Exception as e:
            QMessageBox.critical(self, LANG[self.current_language]["error"], str(e))

    def paintEvent(self, event):
        painter = QPainter(self)
        window_size = self.size()

        scaled_pixmap = self.background_pixmap.scaled(window_size, Qt.KeepAspectRatioByExpanding,
                                                      Qt.SmoothTransformation)

        painter.drawPixmap(0, 0, scaled_pixmap)
        painter.end()


def insert_images_to_excel(image_folder, output_folder, compressed_folder, max_width, max_height, cell_image_width, cell_image_height, progress_callback):
    try:
        subfolders = [sf for sf in os.listdir(image_folder) if os.path.isdir(os.path.join(image_folder, sf))]
        total_files = sum(len(files) for _, _, files in os.walk(image_folder))
        processed_files = 0

        for subfolder in subfolders:
            subfolder_path = os.path.join(image_folder, subfolder)
            compressed_subfolder = os.path.join(compressed_folder, subfolder)
            os.makedirs(compressed_subfolder, exist_ok=True)

            # 创建一个新的工作簿
            wb = Workbook()
            ws = wb.active

            # 获取子文件夹名称作为Excel文件的名称
            excel_file = os.path.join(output_folder, f"{subfolder}.xlsx")

            row, col = 1, 1

            for image_file in sorted(os.listdir(subfolder_path)):
                if image_file.lower().endswith((".png", ".jpg", ".jpeg")):
                    try:
                        img_path = os.path.join(subfolder_path, image_file)
                        img = Image.open(img_path)

                        # 调整图片大小并保存到新的压缩文件夹
                        img.thumbnail((max_width, max_height))
                        compressed_img_path = os.path.join(compressed_subfolder, image_file)
                        img.save(compressed_img_path)

                        # 插入图片到Excel
                        xl_img = XLImage(compressed_img_path)
                        xl_img.width = cell_image_width * 37.795276  # 转换厘米到像素
                        xl_img.height = cell_image_height * 37.795276
                        ws.column_dimensions[get_column_letter(col)].width = xl_img.width / 7.8
                        ws.row_dimensions[row].height = xl_img.height * 0.78
                        ws.add_image(xl_img, f"{get_column_letter(col)}{row}")

                        # 更新计数器
                        col += 1
                        if col > 5:
                            col = 1
                            row += 1
                    except Exception as e:
                        print(f"Error processing {image_file}: {e}")

                    processed_files += 1
                    progress_callback(int(processed_files / total_files * 100))

            wb.save(excel_file)

    except Exception as e:
        raise ValueError(f"Error during processing: {e}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ImportingPicturesIntoExcelApp()
    window.show()
    sys.exit(app.exec_())
