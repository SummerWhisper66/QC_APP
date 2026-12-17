from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QComboBox, QMessageBox, QToolButton)
import os
from PyQt5.QtCore import Qt, QEvent
from math import gcd
from PyQt5.QtGui import QIcon
from CalculatorTools.utils.logger import get_logger

class RatioDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.logger = get_logger()
        self.logger.info("比例计算对话框初始化")
        self.initUI()
        
    def initUI(self):
        self.setWindowTitle('比例计算')
        self.setFixedSize(400, 320)
        layout = QVBoxLayout()
        # 比例选择
        self.ratio_combo = QComboBox()
        self.ratio_combo.addItem('自定义比例')
        self.ratio_combo.addItem('图片3:2', (3,2))
        self.ratio_combo.addItem('图片4:3', (4,3))
        self.ratio_combo.addItem('图片5:4', (5,4))
        self.ratio_combo.addItem('图片7:5', (7,5))
        self.ratio_combo.addItem('图片16:9', (16,9))
        self.ratio_combo.addItem('图片1.85:1.35', (1.85,1.35))
        self.ratio_combo.addItem('机械1:2', (1,2))
        self.ratio_combo.addItem('机械1:5', (1,5))
        self.ratio_combo.addItem('机械1:10', (1,10))
        self.ratio_combo.addItem('机械1:20', (1,20))
        self.ratio_combo.addItem('机械1:50', (1,50))
        self.ratio_combo.addItem('机械1:100', (1,100))
        self.ratio_combo.addItem('机械1:200', (1,200))
        self.ratio_combo.addItem('机械1:500', (1,500))
        self.ratio_combo.addItem('黄金比例1:0.618', (1,0.618))
        self.ratio_combo.addItem('采样率30Hz', (30,1))
        self.ratio_combo.addItem('采样率60Hz', (60,1))
        self.ratio_combo.addItem('采样率44100Hz', (44100,1))
        self.ratio_combo.addItem('采样率48000Hz', (48000,1))
        layout.addWidget(QLabel('选择比例：'))
        layout.addWidget(self.ratio_combo)
        # 基准比例输入
        base_layout = QHBoxLayout()
        self.base1 = QLineEdit('1')
        self.base2 = QLineEdit('1')
        base_layout.addWidget(QLabel('基准比1：'))
        base_layout.addWidget(self.base1)
        base_layout.addWidget(QLabel('基准比2：'))
        base_layout.addWidget(self.base2)
        layout.addLayout(base_layout)
        # 数值输入
        input1_layout = QHBoxLayout()
        self.input1_label = QLabel('第一个数值:')
        self.input1 = QLineEdit()
        input1_layout.addWidget(self.input1_label)
        input1_layout.addWidget(self.input1)
        layout.addLayout(input1_layout)
        input2_layout = QHBoxLayout()
        self.input2_label = QLabel('第二个数值:')
        self.input2 = QLineEdit()
        input2_layout.addWidget(self.input2_label)
        input2_layout.addWidget(self.input2)
        layout.addLayout(input2_layout)
        # 结果显示
        self.result_label = QLabel('比例结果:')
        self.simplify_label = QLabel('最简比:')
        layout.addWidget(self.result_label)
        layout.addWidget(self.simplify_label)
        # 按钮
        btn_layout = QHBoxLayout()
        self.calc_btn = QPushButton('计算')
        self.help_btn = QPushButton('Help')
        self.help_btn.setToolTip('使用说明')
        self.help_btn.clicked.connect(self.show_help)
        self.close_btn = QPushButton('关闭')
        btn_layout.addWidget(self.calc_btn)
        btn_layout.addWidget(self.help_btn)
        btn_layout.addWidget(self.close_btn)
        layout.addLayout(btn_layout)
        self.setLayout(layout)
        # 信号
        self.ratio_combo.currentIndexChanged.connect(self.on_ratio_changed)
        self.calc_btn.clicked.connect(self.auto_calculate)
        self.close_btn.clicked.connect(self.close)
        self.on_ratio_changed()

    def event(self, event):
        # 移除标准帮助按钮事件处理
        return super().event(event)

    def on_ratio_changed(self):
        idx = self.ratio_combo.currentIndex()
        if idx == 0:
            self.base1.setReadOnly(False)
            self.base2.setReadOnly(False)
        else:
            ratio = self.ratio_combo.currentData()
            self.base1.setText(str(ratio[0]))
            self.base2.setText(str(ratio[1]))
            self.base1.setReadOnly(True)
            self.base2.setReadOnly(True)
        # 清空输入和结果
        self.input1.clear()
        self.input2.clear()
        self.result_label.setText('比例结果:')
        self.simplify_label.setText('最简比:')
    def auto_calculate(self):
        try:
            b1 = float(self.base1.text())
            b2 = float(self.base2.text())
            v1 = self.input1.text().strip()
            v2 = self.input2.text().strip()
            
            self.logger.info(f"比例计算: 基准比例 {b1}:{b2}, 输入值1: '{v1}', 输入值2: '{v2}'")
            
            # 阻断信号，防止递归
            self.input1.blockSignals(True)
            self.input2.blockSignals(True)
            
            if v1 and not v2:
                v1 = float(v1)
                v2 = v1 * b2 / b1
                self.input2.setText(str(v2))
                self.logger.info(f"根据输入值1计算: {v1} -> {v2}")
            elif v2 and not v1:
                v2 = float(v2)
                v1 = v2 * b1 / b2
                self.input1.setText(str(v1))
                self.logger.info(f"根据输入值2计算: {v2} -> {v1}")
            elif v1 and v2:
                v1 = float(v1)
                v2 = float(v2)
                if v2 == 0:
                    self.result_label.setText('比例结果: 除数不能为零')
                    self.simplify_label.setText('最简比:')
                    self.logger.warning("比例计算失败: 第二个比值不能为零")
                    self.input1.blockSignals(False)
                    self.input2.blockSignals(False)
                    return
                ratio = v1 / v2
                self.result_label.setText(f'比例结果: {ratio}')
                
                # 最简比
                n1, n2 = v1, v2
                try:
                    n1, n2 = int(round(v1*10000)), int(round(v2*10000))
                    d = gcd(n1, n2)
                    n1 //= d
                    n2 //= d
                    self.simplify_label.setText(f'最简比: {n1}:{n2}')
                    self.logger.info(f"比例计算成功: {v1}:{v2} = {ratio}, 最简比: {n1}:{n2}")
                except Exception as e:
                    self.simplify_label.setText('最简比: 无法化简')
                    self.logger.warning(f"最简比计算失败: {str(e)}")
                    
                self.input1.blockSignals(False)
                self.input2.blockSignals(False)
                return
            else:
                self.result_label.setText('比例结果:')
                self.simplify_label.setText('最简比:')
                self.logger.debug("比例计算: 输入为空")
                
            self.input1.blockSignals(False)
            self.input2.blockSignals(False)
            
        except Exception as e:
            self.input1.blockSignals(False)
            self.input2.blockSignals(False)
            self.result_label.setText('比例结果: 输入有误')
            self.simplify_label.setText('最简比:')
            self.logger.error(f"比例计算失败: {str(e)}")
    def show_help(self):
        try:
            help_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ratio_help.txt')
            with open(help_path, 'r', encoding='utf-8') as f:
                help_text = f.read()
        except Exception:
            help_text = '未找到帮助文档。'
        QMessageBox.information(self, '比例计算使用说明', help_text) 