"""
消息对话框模块
统一管理所有提示框、确认框、警告框等
"""

from PyQt5.QtWidgets import QMessageBox, QDialog, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QTextEdit
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon, QFont
from ..config.constants import ICON_PATH
import os


class MessageDialogs:
    """
    消息对话框管理类
    提供统一的对话框接口
    """
    
    @staticmethod
    def _create_message_box(parent, title, message, icon_type):
        """创建基础消息框"""
        msg_box = QMessageBox(parent)
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        msg_box.setIcon(icon_type)
        try:
            msg_box.setWindowIcon(QIcon(ICON_PATH))
        except:
            pass  # 如果图标加载失败，忽略错误
        return msg_box
    
    @staticmethod
    def show_info(parent, title, message):
        """显示信息对话框"""
        msg_box = MessageDialogs._create_message_box(parent, title, message, QMessageBox.Information)
        msg_box.setStandardButtons(QMessageBox.Ok)
        return msg_box.exec_()
    
    @staticmethod
    def show_warning(parent, title, message):
        """显示警告对话框"""
        msg_box = MessageDialogs._create_message_box(parent, title, message, QMessageBox.Warning)
        msg_box.setStandardButtons(QMessageBox.Ok)
        return msg_box.exec_()
    
    @staticmethod
    def show_error(parent, title, message):
        """显示错误对话框"""
        msg_box = MessageDialogs._create_message_box(parent, title, message, QMessageBox.Critical)
        msg_box.setStandardButtons(QMessageBox.Ok)
        return msg_box.exec_()
    
    @staticmethod
    def show_question(parent, title, message):
        """显示询问对话框（是/否）"""
        msg_box = MessageDialogs._create_message_box(parent, title, message, QMessageBox.Question)
        msg_box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg_box.setDefaultButton(QMessageBox.No)
        result = msg_box.exec_()
        return result == QMessageBox.Yes
    
    @staticmethod
    def show_size_comparison_warning(parent, comparison_type, folder_structure):
        """显示图片尺寸比较警告"""
        if comparison_type == "smaller":
            title = "图片尺寸警告"
            message = ("目标尺寸 > 原图尺寸\n\n"
                      "检测到文件夹内部分图片尺寸小于设定的目标尺寸。\n"
                      "为保证图片质量，程序不会放大这些图片。\n\n"
                      "建议使用专业的图片放大工具处理小尺寸图片，\n"
                      "或重新设置更小的目标尺寸。\n\n"
                      "程序将不会继续执行。")
            MessageDialogs.show_warning(parent, title, message)
            return False
        
        elif comparison_type == "equal":
            title = "图片尺寸提示"
            message = ("目标尺寸 = 原图尺寸\n\n"
                      "检测到设定的目标尺寸与原图尺寸相同。\n"
                      "文件夹内的图片将不会被压缩处理。\n\n"
                      "是否仍要继续执行将图片插入Excel的操作？")
            return MessageDialogs.show_question(parent, title, message)
        
        elif comparison_type == "larger":
            title = "图片压缩提示"
            message = ("目标尺寸 < 原图尺寸\n\n"
                      "程序将按照设定的目标尺寸压缩图片，\n"
                      "然后将压缩后的图片插入到Excel中。\n\n"
                      "是否继续执行？")
            return MessageDialogs.show_question(parent, title, message)
        
        return False
    
    @staticmethod
    def show_path_conflict_dialog(parent):
        """显示路径冲突对话框"""
        title = "路径冲突警告"
        message = ("图片输入文件夹和图片输出文件夹路径一致！\n\n"
                  "这将导致压缩后的图片覆盖原始图片文件。\n\n"
                  "是否要将压缩后的图片覆盖原图？")
        return MessageDialogs.show_question(parent, title, message)
    
    @staticmethod
    def show_no_output_path_dialog(parent):
        """显示未指定输出路径对话框"""
        title = "未指定图片输出路径"
        message = ("您没有指定图片压缩保存路径。\n\n"
                  "是否要覆盖原始图片文件？")
        return MessageDialogs.show_question(parent, title, message)
    
    @staticmethod
    def show_force_resize_warning(parent):
        """显示强制调整尺寸警告"""
        title = "强制调整尺寸警告"
        message = ("您已勾选\"强制按照目标尺寸压缩图片\"选项。\n\n"
                  "启用此选项后，图片将被强制压缩至目标尺寸，\n"
                  "可能会改变图片的宽高比，导致图片变形。\n\n"
                  "如果未勾选此选项，程序将按照原始图片比例\n"
                  "进行等比例缩放，保持图片不变形。\n\n"
                  "是否继续使用强制调整模式？")
        return MessageDialogs.show_question(parent, title, message)
    
    @staticmethod
    def show_folder_structure_info(parent, structure_info):
        """显示文件夹结构信息"""
        title = "文件夹结构检测结果"
        message = f"检测到的文件夹结构：\n\n{structure_info}\n\n程序将按此结构处理图片。"
        MessageDialogs.show_info(parent, title, message)

    @staticmethod
    def show_skip_mixed_size_dialog(parent, file_list):
        """
        显示混合尺寸文件的跳过确认对话框。
        """
        title = "图片尺寸混合警告"
        
        # 格式化文件列表以供显示
        max_files_to_show = 15
        files_text = ""
        for i, file_path in enumerate(file_list):
            if i < max_files_to_show:
                files_text += f"  - {os.path.basename(file_path)}\n"
        if len(file_list) > max_files_to_show:
            files_text += f"  ...等共 {len(file_list)} 个文件"

        message = (
            "检测到以下文件的尺寸小于或等于目标尺寸:\n\n"
            f"{files_text}\n\n"
            "为保证图片质量，这些文件默认不会被放大。\n"
            "是否要跳过这些文件，仅处理其余尺寸较大的图片？"
        )
        
        return MessageDialogs.show_question(parent, title, message)


class HelpDialog(QDialog):
    """
    帮助对话框类
    显示详细的操作说明和压缩逻辑
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("帮助信息")
        self.setWindowModality(Qt.ApplicationModal)
        self.resize(600, 500)
        try:
            self.setWindowIcon(QIcon(ICON_PATH))
        except:
            pass
        
        self.setupUI()
    
    def setupUI(self):
        """设置UI界面"""
        layout = QVBoxLayout()
        
        # 标题
        title_label = QLabel("图片导入Excel应用程序 - 帮助信息")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # 帮助内容
        help_text = QTextEdit()
        help_text.setReadOnly(True)
        help_content = self._get_help_content()
        help_text.setHtml(help_content)
        
        # 优化样式，使其更美观
        help_text.setStyleSheet("""
            QTextEdit {
                background-color: #F7FAFC;
                border: 1px solid #E2E8F0;
                border-radius: 5px;
                padding: 10px;
                font-size: 11pt;
            }
        """)
        
        layout.addWidget(help_text)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        close_button = QPushButton("关闭")
        close_button.clicked.connect(self.accept)
        button_layout.addWidget(close_button)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def _get_help_content(self):
        """获取HTML格式的帮助内容"""
        return """
<style>
    body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; line-height: 1.6; }
    h1 { font-size: 18pt; color: #2C5282; border-bottom: 2px solid #3A7BD5; padding-bottom: 5px; margin-top: 0; }
    h2 { font-size: 14pt; color: #2D3748; margin-top: 20px; border-bottom: 1px solid #E2E8F0; padding-bottom: 3px;}
    p, li { color: #4A5568; }
    b { color: #2B6CB0; }
    ul { padding-left: 20px; }
    .note { background-color: #EBF8FF; border-left: 4px solid #3182CE; padding: 10px; margin-top: 15px; }
    .code { font-family: "Courier New", Courier, monospace; background-color: #EDF2F7; padding: 2px 5px; border-radius: 3px; }
</style>

<h1>图片导入Excel应用程序 - 帮助信息</h1>

<h2>功能说明</h2>
<p>本应用程序旨在帮助用户将指定文件夹中的大量图片文件，经过批量压缩处理后，方便、快捷地插入到Excel文档中。</p>

<h2>主要功能</h2>
<ul>
    <li><b>图片压缩</b>: 将图片批量压缩到用户指定的目标尺寸和质量。</li>
    <li><b>Excel插入</b>: 将处理完成的图片，按照用户设定的布局规则，自动插入到Excel表格中。</li>
    <li><b>多种布局</b>: 支持<b>按行排列</b>或<b>按列排列</b>图片，满足不同场景的需求。</li>
</ul>

<h2>使用步骤</h2>
<ol>
    <li>选择包含图片的<b>输入文件夹</b>。</li>
    <li>选择用于保存最终生成的Excel文件的<b>输出文件夹</b>。</li>
    <li>设置图片压缩参数，例如<b>目标尺寸</b>和<b>压缩质量</b>。</li>
    <li>设置Excel插入参数，例如<b>排列方式</b>、<b>每行/列数量</b>以及图片在单元格中的<b>尺寸</b>。</li>
    <li>点击<b>"开始处理"</b>按钮，程序将自动执行所有操作。</li>
</ol>

<h2>核心逻辑说明</h2>
<h3>压缩逻辑</h3>
<ul>
    <li><b>默认模式</b> (不勾选"强制压缩"): 程序会按照图片的<b>原始宽高比</b>进行等比例缩放，以确保图片<b>不会变形</b>。最终图片的尺寸会尽量接近目标尺寸，但某一边的长度可能小于目标值。</li>
    <li><b>强制模式</b> (勾选"强制压缩"): 程序会严格按照用户设定的<b>目标尺寸</b>进行压缩，这可能会<b>改变图片的原始宽高比</b>，导致图片出现拉伸或压扁的变形。</li>
</ul>

<h3>图片尺寸处理</h3>
<ul>
    <li>如果<b>目标尺寸 > 原图尺寸</b>: 为避免图片模糊，程序会<b>拒绝放大</b>图片，并建议您使用专业的图片放大工具。</li>
    <li>如果<b>目标尺寸 = 原图尺寸</b>: 图片将<b>不被处理</b>，程序会询问您是否直接将其插入Excel。</li>
    <li>如果<b>目标尺寸 < 原图尺寸</b>: 程序将根据您选择的压缩逻辑（默认或强制）对图片进行<b>压缩处理</b>。</li>
</ul>

<h3>Excel布局</h3>
<ul>
    <li><b>按行排列</b>: 从左到右逐个填充单元格，当达到设定的"每行图片数量"后，自动换到下一行。</li>
    <li><b>按列排列</b>: 从上到下逐个填充单元格，当达到设定的"每列图片数量"后，自动换到下一列。</li>
    <li><b>工作表</b>: 程序会为输入文件夹中的<b>每一个子文件夹</b>，在最终的Excel文档中创建一个对应名称的工作表。</li>
</ul>

<hr>

<h2>核心布局参数详解</h2>
<p>以下参数共同决定了图片在Excel中的最终<b>尺寸</b>和<b>位置</b>，理解它们是实现精确布局的关键。</p>

<h4>尺寸控制组</h4>
<p>这两个参数直接设定了每张图片在Excel中的视觉大小。</p>
<ul>
    <li><code>插入图片宽度 / 高度</code>: 您在此处设定的厘米(cm)值，将作为图片插入工作表后的实际显示尺寸。</li>
</ul>

<h4>间距与定位组</h4>
<p>这组参数通过计算和设置单元格的尺寸，来控制图片之间的视觉间距。</p>
<ul>
    <li><code>图片垂直间距</code>: 这个值会与<b>插入图片高度</b>相加，共同决定Excel中<b>行的高度</b>。它能直接、可靠地控制上下图片之间的垂直空白。</li>
    <li><code>图片水平间距</code>: 这个值会与<b>插入图片宽度</b>相加，计算出一个期望的"物理总宽度"。</li>
    <li><code>列宽转换系数</code>: 这是一个<b>校准因子</b>。由于Excel的列宽单位不固定，此系数用于将您期望的"物理总宽度"(cm)估算为Excel内部的列宽单位。
        <ul>
            <li>如果图片<b>水平间距过大</b>，请<b>调小</b>此系数。</li>
            <li>如果图片<b>水平间距过小或重叠</b>，请<b>调大</b>此系数。</li>
        </ul>
    </li>
</ul>


<div class="note">
    <p><b>注意</b>:
        <br>• 建议在处理大量图片前，先对原始图片文件进行<b>备份</b>。
        <br>• 处理大量高清图片可能需要较长时间，请耐心等待，期间请勿关闭程序。
    </p>
</div>
        """.strip()


def show_help_dialog(parent):
    """显示帮助对话框"""
    dialog = HelpDialog(parent)
    dialog.exec_() 