from PyQt5.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QPushButton, QLineEdit, QGridLayout
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon, QPixmap, QKeyEvent, QPalette, QBrush
from CalculatorTools.core.calculator import Calculator
from CalculatorTools.ui.ratio_dialog import RatioDialog
from CalculatorTools.ui.sum_dialog import SumDialog
from CalculatorTools.ui.fraction_dialog import FractionDialog
from CalculatorTools.utils.logger import get_logger
import os
import math

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.calculator = Calculator()
        self.expression = ''  # 新增表达式变量
        self.result_shown = False  # 标记是否刚显示结果
        self.logger = get_logger()
        self.logger.info("主窗口初始化开始")
        self.initUI()
        self.logger.info("主窗口初始化完成")
        
    def initUI(self):
        # 设置窗口标题和图标
        self.setWindowTitle('计算器')
        # 获取CalculatorTools目录的绝对路径
        calculator_tools_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        icon_path = os.path.join(calculator_tools_dir, 'icon', '白猫.png')
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
            self.logger.info(f"图标加载成功: {icon_path}")
        else:
            self.logger.warning(f"图标文件未找到: {icon_path}")
        
        # 设置窗口大小
        self.setFixedSize(400, 600)
        
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建主布局
        main_layout = QVBoxLayout(central_widget)
        
        # 创建显示框
        self.display = QLineEdit()
        self.display.setFixedHeight(50)
        self.display.setAlignment(Qt.AlignRight)
        self.display.setReadOnly(True)
        self.display.setText('0')
        main_layout.addWidget(self.display)
        self.display.textChanged.connect(self.on_display_text_changed)
        
        # 创建按钮网格
        button_grid = QGridLayout()
        # 第一行：x^y、√、C、×（关闭程序）
        pow_button = QPushButton('x^y')
        pow_button.setFixedSize(80, 80)
        pow_button.clicked.connect(self.power_operation)
        button_grid.addWidget(pow_button, 0, 0)
        sqrt_button = QPushButton('√')
        sqrt_button.setFixedSize(80, 80)
        sqrt_button.clicked.connect(self.sqrt_operation)
        button_grid.addWidget(sqrt_button, 0, 1)
        c_button = QPushButton('C')
        c_button.setFixedSize(80, 80)
        c_button.clicked.connect(self.clear)
        button_grid.addWidget(c_button, 0, 2)
        close_button = QPushButton('退出应用')
        close_button.setFixedSize(80, 80)
        close_button.clicked.connect(self.close)
        button_grid.addWidget(close_button, 0, 3)
        # 第二行：7、8、9、+
        for j, n in enumerate(['7', '8', '9', '+']):
            btn = QPushButton(n)
            btn.setFixedSize(80, 80)
            if n.isdigit():
                btn.clicked.connect(lambda checked, x=n: self.input_number(x))
            else:
                btn.clicked.connect(lambda checked, op=n: self.set_operation(op))
            button_grid.addWidget(btn, 1, j)
        # 第三行：4、5、6、-
        for j, n in enumerate(['4', '5', '6', '-']):
            btn = QPushButton(n)
            btn.setFixedSize(80, 80)
            if n.isdigit():
                btn.clicked.connect(lambda checked, x=n: self.input_number(x))
            else:
                btn.clicked.connect(lambda checked, op=n: self.set_operation(op))
            button_grid.addWidget(btn, 2, j)
        # 第四行：1、2、3、×
        for j, n in enumerate(['1', '2', '3', '×']):
            btn = QPushButton(n)
            btn.setFixedSize(80, 80)
            if n.isdigit():
                btn.clicked.connect(lambda checked, x=n: self.input_number(x))
            else:
                btn.clicked.connect(lambda checked, op=n: self.set_operation(op))
            button_grid.addWidget(btn, 3, j)
        # 第五行：0（占两格）、=、÷
        zero_button = QPushButton('0')
        zero_button.setFixedSize(80*2+10, 80)
        zero_button.clicked.connect(lambda checked, n='0': self.input_number(n))
        button_grid.addWidget(zero_button, 4, 0, 1, 2)  # 占两格
        equal_button = QPushButton('=')
        equal_button.setFixedSize(80, 80)
        equal_button.clicked.connect(self.calculate)
        button_grid.addWidget(equal_button, 4, 2)
        divide_button = QPushButton('÷')
        divide_button.setFixedSize(80, 80)
        divide_button.clicked.connect(lambda checked, op='÷': self.set_operation(op))
        button_grid.addWidget(divide_button, 4, 3)
        # 第六行：比例、多项求和、分数运算、小数点
        ratio_button = QPushButton('比例')
        ratio_button.setFixedSize(80, 80)
        ratio_button.clicked.connect(self.show_ratio_dialog)
        button_grid.addWidget(ratio_button, 5, 0)
        sum_button = QPushButton('多项求和')
        sum_button.setFixedSize(80, 80)
        sum_button.clicked.connect(self.show_sum_dialog)
        button_grid.addWidget(sum_button, 5, 1)
        fraction_button = QPushButton('分数运算')
        fraction_button.setFixedSize(80, 80)
        fraction_button.clicked.connect(self.show_fraction_dialog)
        button_grid.addWidget(fraction_button, 5, 2)
        dot_button = QPushButton('.')
        dot_button.setFixedSize(80, 80)
        dot_button.clicked.connect(self.input_decimal)
        button_grid.addWidget(dot_button, 5, 3)
        main_layout.addLayout(button_grid)
        
        # 设置背景图片（QPalette方式，兼容中文路径）
        # 使用与图标相同的路径基准
        background_path = os.path.join(calculator_tools_dir, 'BackgroundImage', '00104-3800020269.png')
        if os.path.exists(background_path):
            palette = QPalette()
            pixmap = QPixmap(background_path)
            pixmap = pixmap.scaled(self.size(), Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
            palette.setBrush(QPalette.Window, QBrush(pixmap))
            self.setPalette(palette)
            self.logger.info(f"背景图片加载成功: {background_path}")
        else:
            self.logger.warning(f"背景图片未找到: {background_path}")
    
    def input_number(self, number):
        if self.result_shown:
            self.expression = ''
            self.calculator.clear()
            self.result_shown = False
        result = self.calculator.input_number(number)
        self.expression += number
        self.display.setText(self.expression)
    
    def input_decimal(self):
        if self.result_shown:
            self.expression = ''
            self.calculator.clear()
            self.result_shown = False
        result = self.calculator.input_decimal()
        self.expression += '.'
        self.display.setText(self.expression)
    
    def set_operation(self, operation):
        if self.result_shown:
            self.expression = self.calculator.current_number
            self.result_shown = False
        if not self.expression:
            self.expression = '0'
        # 先补全此前未闭合的 sqrt( 括号，否则后续运算符会拼出非法表达式
        unclosed = self.expression.count('(') - self.expression.count(')')
        if unclosed > 0:
            self.expression += ')' * unclosed
        # 检查最后一个字符是否为运算符，若是则替换（不调用set_operation）
        if self.expression[-1:] in '+-×÷':
            self.expression = self.expression[:-1] + operation
        else:
            self.expression += operation
            self.calculator.set_operation(operation)
        self.display.setText(self.expression)
    
    def calculate(self):
        expr = self.expression.replace('×', '*').replace('÷', '/')
        self.logger.info(f"计算表达式: {self.expression} -> {expr}")
        
        # 自动补全括号
        left = expr.count('(')
        right = expr.count(')')
        if left > right:
            expr += ')' * (left - right)
            self.logger.debug(f"自动补全括号后: {expr}")
            
        try:
            if expr and expr[-1] in '+-*/':
                expr = expr[:-1]
            result = eval(expr, {'__builtins__': None, 'sqrt': math.sqrt})
            self.display.setText(str(result))
            self.expression = ''
            self.result_shown = True
            self.calculator.clear()
            self.calculator.current_number = str(result)
            self.logger.info(f"表达式计算成功: {result}")
        except Exception as e:
            self.display.setText('错误')
            self.expression = ''
            self.result_shown = True
            self.calculator.clear()
            self.logger.error(f"表达式计算失败: {str(e)}")
    
    def clear(self):
        result = self.calculator.clear()
        self.expression = ''
        self.display.setText('0')
    
    def show_ratio_dialog(self):
        self.logger.info("打开比例计算对话框")
        dialog = RatioDialog(self)
        dialog.exec_()

    def keyPressEvent(self, event: QKeyEvent):
        key = event.key()
        text = event.text()
        # 支持数字和小数点
        if text.isdigit():
            self.input_number(text)
        elif text == '.':
            self.input_decimal()
        # 支持运算符
        elif text in '+-*/':
            op_map = {'+': '+', '-': '-', '*': '×', '/': '÷'}
            if text in op_map:
                self.set_operation(op_map[text])
        # 回车等于
        elif key in (Qt.Key_Enter, Qt.Key_Return):
            self.calculate()
        # 退格删除最后一位
        elif key == Qt.Key_Backspace:
            if self.expression:
                self.expression = self.expression[:-1]
                self.display.setText(self.expression or '0')
            if self.calculator.current_number:
                self.calculator.current_number = self.calculator.current_number[:-1]
        else:
            super().keyPressEvent(event)

    def on_display_text_changed(self, text):
        # 只在粘贴多行时自动求和，且只在显示框可编辑时处理
        if '\n' in text or '\r' in text:
            lines = text.strip().splitlines()
            numbers = []
            for line in lines:
                try:
                    numbers.append(float(line.strip()))
                except Exception:
                    continue
            if numbers:
                total = sum(numbers)
                self.display.setText(str(total))
                self.calculator.current_number = str(total)
                self.calculator.first_number = None
                self.calculator.operation = None
                self.calculator.new_number = True

    def power_operation(self):
        # 幂运算，插入**
        if self.result_shown:
            self.expression = self.calculator.current_number
            self.result_shown = False
        # 若表达式为空，补0
        if not self.expression:
            self.expression = '0'
        # 若最后是运算符，不能直接插入**
        if self.expression[-1:] in '+-×÷**':
            return
        self.expression += '**'
        self.display.setText(self.expression)

    def sqrt_operation(self):
        # 根号运算，插入sqrt(
        if self.result_shown:
            self.expression = ''
            self.result_shown = False
        self.expression += 'sqrt('
        self.display.setText(self.expression)

    def show_sum_dialog(self):
        self.logger.info("打开多项求和对话框")
        dialog = SumDialog(self)
        dialog.exec_()
    
    def show_fraction_dialog(self):
        self.logger.info("打开分数运算对话框")
        dialog = FractionDialog(self)
        dialog.exec_()