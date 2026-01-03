from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QHBoxLayout
from fractions import Fraction
from CalculatorTools.utils.logger import get_logger
import re

class FractionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('分数运算')
        self.setFixedSize(350, 180)
        self.logger = get_logger()
        self.logger.info("分数运算对话框初始化")
        layout = QVBoxLayout()
        self.input_label = QLabel('请输入分数表达式（如 1/2+3/4）：')
        layout.addWidget(self.input_label)
        self.input_edit = QLineEdit()
        layout.addWidget(self.input_edit)
        self.result_label = QLabel('结果：')
        layout.addWidget(self.result_label)
        btn_layout = QHBoxLayout()
        self.calc_btn = QPushButton('计算')
        self.close_btn = QPushButton('关闭')
        btn_layout.addWidget(self.calc_btn)
        btn_layout.addWidget(self.close_btn)
        layout.addLayout(btn_layout)
        self.setLayout(layout)
        self.calc_btn.clicked.connect(self.calculate_fraction)
        self.close_btn.clicked.connect(self.close)
    
    def calculate_fraction(self):
        expr = self.input_edit.text().replace(' ', '')
        self.logger.info(f"分数运算输入: {expr}")
        
        try:
            # 只允许数字、/、+、-、*、(、)
            for c in expr:
                if c not in '0123456789/+-*()':
                    raise ValueError('非法字符')
            
            # 将分数字面量转换为Fraction对象的字符串表示
            # 使用正则表达式找到所有分数（格式：数字/数字）
            def replace_fraction(match):
                return f"Fraction('{match.group()}')"
            
            # 匹配分数格式：一个或多个数字 + "/" + 一个或多个数字
            fraction_pattern = r'\b\d+/\d+\b'
            processed_expr = re.sub(fraction_pattern, replace_fraction, expr)
            self.logger.debug(f"处理后的分数表达式: {processed_expr}")
            
            # 用Fraction安全计算
            result = eval(processed_expr, {'__builtins__': None, 'Fraction': Fraction}, {'Fraction': Fraction})
            
            # 确保结果是分数类型
            if not isinstance(result, Fraction):
                result = Fraction(result).limit_denominator()
            
            self.result_label.setText(f'结果：{result}')
            self.logger.info(f"分数运算成功: {expr} = {result}")
        except Exception as e:
            self.result_label.setText('结果：表达式有误')
            self.logger.error(f"分数运算失败: {expr}, 错误: {str(e)}") 