from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QTextEdit, QPushButton, QHBoxLayout
from CalculatorTools.utils.logger import get_logger

class SumDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('多项求和')
        self.setFixedSize(350, 250)
        self.logger = get_logger()
        self.logger.info("多项求和对话框初始化")
        layout = QVBoxLayout()
        self.input_label = QLabel('请输入多行数字，每行一个：')
        layout.addWidget(self.input_label)
        self.text_edit = QTextEdit()
        layout.addWidget(self.text_edit)
        self.result_label = QLabel('结果：')
        layout.addWidget(self.result_label)
        btn_layout = QHBoxLayout()
        self.calc_btn = QPushButton('计算')
        self.close_btn = QPushButton('关闭')
        btn_layout.addWidget(self.calc_btn)
        btn_layout.addWidget(self.close_btn)
        layout.addLayout(btn_layout)
        self.setLayout(layout)
        self.calc_btn.clicked.connect(self.calculate_sum)
        self.close_btn.clicked.connect(self.close)
    def calculate_sum(self):
        lines = self.text_edit.toPlainText().splitlines()
        self.logger.info(f"多项求和输入: {len(lines)}行数据")
        
        numbers = []
        for line in lines:
            try:
                number = float(line.strip())
                numbers.append(number)
            except Exception:
                continue
        
        if numbers:
            total = sum(numbers)
            self.result_label.setText(f'结果：{total}')
            self.logger.info(f"多项求和成功: {len(numbers)}个有效数字，总和为{total}")
        else:
            self.result_label.setText('结果：无有效数字')
            self.logger.warning("多项求和失败: 没有找到有效数字") 