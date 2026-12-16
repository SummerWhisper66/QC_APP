# -*- coding: utf-8 -*-
"""
画布对话框模块
Canvas Dialog Module

Author: MiemieY
Date: 2025.01.14

Description:
    提供可视化的图片裁剪区域选择界面
"""

import os
from typing import Optional
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QComboBox, QGraphicsView, QGraphicsScene, QGraphicsPixmapItem,
    QGraphicsRectItem, QGraphicsEllipseItem, QGraphicsPolygonItem,
    QFileDialog, QGroupBox, QSpinBox, QCheckBox, QApplication
)
from PyQt5.QtCore import Qt, QRectF, QPointF, pyqtSignal
from PyQt5.QtGui import (
    QPixmap, QPen, QBrush, QColor, QPainter, 
    QPolygonF, QIcon, QCursor
)

from ..utils.logger import LoggerMixin
from ..utils.helpers import validate_image_path
from ..core.crop_shapes import CropRegion, CropShapeType
from .styles import (
    DIALOG_STYLE, GRAPHICS_VIEW_STYLE, 
    apply_button_style, get_complete_stylesheet
)


class InteractiveCropItem:
    """交互式裁剪项基类"""
    
    def __init__(self, graphics_item, shape_type):
        self.graphics_item = graphics_item
        self.shape_type = shape_type
        self.setup_item()
    
    def setup_item(self):
        """设置图形项属性"""
        self.graphics_item.setFlag(self.graphics_item.ItemIsMovable, True)
        self.graphics_item.setFlag(self.graphics_item.ItemIsSelectable, True)
        self.graphics_item.setFlag(self.graphics_item.ItemSendsGeometryChanges, True)
        
        # 设置外观
        pen = QPen(QColor(52, 152, 219), 3)  # 蓝色边框
        pen.setStyle(Qt.DashLine)
        self.graphics_item.setPen(pen)
        
        # 设置半透明填充
        brush = QBrush(QColor(52, 152, 219, 50))
        self.graphics_item.setBrush(brush)
    
    def get_crop_region(self) -> CropRegion:
        """获取裁剪区域"""
        rect = self.graphics_item.boundingRect()
        pos = self.graphics_item.pos()
        
        return CropRegion(
            x=int(pos.x() + rect.x()),
            y=int(pos.y() + rect.y()),
            width=int(rect.width()),
            height=int(rect.height()),
            shape_type=self.shape_type
        )


class CustomDrawingView(QGraphicsView):
    """支持自定义绘制的图形视图"""
    
    drawing_finished = pyqtSignal(list)  # 绘制完成信号
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setDragMode(QGraphicsView.NoDrag)
        self.setRenderHint(QPainter.Antialiasing)
        
        self.drawing_mode = False
        self.drawing_points = []
        self.temp_lines = []
    
    def start_drawing(self):
        """开始自定义绘制"""
        self.drawing_mode = True
        self.drawing_points = []
        self.temp_lines = []
        self.setCursor(QCursor(Qt.CrossCursor))
    
    def finish_drawing(self):
        """完成自定义绘制"""
        self.drawing_mode = False
        self.setCursor(QCursor(Qt.ArrowCursor))
        
        # 清除临时线条
        for line in self.temp_lines:
            self.scene().removeItem(line)
        self.temp_lines = []
        
        if len(self.drawing_points) >= 3:
            self.drawing_finished.emit(self.drawing_points)
        
        self.drawing_points = []
    
    def mousePressEvent(self, event):
        if self.drawing_mode and event.button() == Qt.LeftButton:
            # 添加点到绘制列表
            scene_pos = self.mapToScene(event.pos())
            self.drawing_points.append((scene_pos.x(), scene_pos.y()))
            
            # 绘制临时线条
            if len(self.drawing_points) > 1:
                start_point = QPointF(*self.drawing_points[-2])
                end_point = QPointF(*self.drawing_points[-1])
                
                pen = QPen(QColor(231, 76, 60), 2)  # 红色线条
                pen.setStyle(Qt.DashLine)
                line = self.scene().addLine(
                    start_point.x(), start_point.y(),
                    end_point.x(), end_point.y(), 
                    pen
                )
                self.temp_lines.append(line)
        
        elif self.drawing_mode and event.button() == Qt.RightButton:
            # 右键完成绘制
            self.finish_drawing()
        
        else:
            super().mousePressEvent(event)


class CanvasDialog(QDialog, LoggerMixin):
    """
    画布对话框
    提供可视化的图片裁剪区域选择功能
    """
    
    # 信号定义
    crop_region_selected = pyqtSignal(object)  # 裁剪区域选择信号
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("裁剪区域选择")
        self.setWindowFlags(Qt.Dialog | Qt.WindowTitleHint | Qt.WindowCloseButtonHint)
        self.resize(900, 700)
        
        # 设置样式
        self.setStyleSheet(DIALOG_STYLE)
        
        # 初始化变量
        self.image_path = None
        self.image_item = None
        self.current_crop_item = None
        self.crop_region = None
        
        # 创建UI
        self.setup_ui()
        self.setup_connections()
        
        self.log_info("画布对话框初始化完成")
    
    def setup_ui(self):
        """设置用户界面"""
        layout = QVBoxLayout(self)
        
        # 顶部控制区域
        control_group = self.create_control_group()
        layout.addWidget(control_group)
        
        # 画布区域
        canvas_group = self.create_canvas_group()
        layout.addWidget(canvas_group)
        
        # 底部按钮区域
        button_layout = self.create_button_layout()
        layout.addLayout(button_layout)
    
    def create_control_group(self):
        """创建控制组"""
        group = QGroupBox("裁剪设置")
        layout = QVBoxLayout(group)
        
        # 图片选择行
        image_layout = QHBoxLayout()
        image_layout.addWidget(QLabel("选择图片:"))
        
        self.image_path_edit = QLabel("请选择一张图片作为模板，用于确定批量裁剪后图片的形状...")
        self.image_path_edit.setStyleSheet("QLabel { color: #95A5A6; font-style: italic; }")
        image_layout.addWidget(self.image_path_edit, 1)
        
        self.browse_image_button = QPushButton("浏览")
        apply_button_style(self.browse_image_button, "browse")
        image_layout.addWidget(self.browse_image_button)
        
        layout.addLayout(image_layout)
        
        # 形状选择行
        shape_layout = QHBoxLayout()
        shape_layout.addWidget(QLabel("裁剪形状:"))
        
        self.shape_combo = QComboBox()
        self.shape_combo.addItems([
            "矩形区域", "圆形区域", "三角形区域", 
            "菱形区域", "自定义区域"
        ])
        shape_layout.addWidget(self.shape_combo)
        
        # 尺寸设置
        shape_layout.addWidget(QLabel("宽度:"))
        self.width_spinbox = QSpinBox()
        self.width_spinbox.setRange(10, 2000)
        self.width_spinbox.setValue(200)
        shape_layout.addWidget(self.width_spinbox)
        
        shape_layout.addWidget(QLabel("高度:"))
        self.height_spinbox = QSpinBox()
        self.height_spinbox.setRange(10, 2000)
        self.height_spinbox.setValue(150)
        shape_layout.addWidget(self.height_spinbox)
        
        self.aspect_ratio_checkbox = QCheckBox("保持宽高比")
        self.aspect_ratio_checkbox.setChecked(True)
        shape_layout.addWidget(self.aspect_ratio_checkbox)
        
        shape_layout.addStretch()
        layout.addLayout(shape_layout)
        
        return group
    
    def create_canvas_group(self):
        """创建画布组"""
        group = QGroupBox("图片预览与裁剪区域")
        layout = QVBoxLayout(group)
        
        # 创建自定义图形视图
        self.graphics_view = CustomDrawingView()
        self.graphics_view.setStyleSheet(GRAPHICS_VIEW_STYLE)
        self.graphics_view.setMinimumHeight(400)
        
        # 创建场景
        self.graphics_scene = QGraphicsScene()
        self.graphics_view.setScene(self.graphics_scene)
        
        layout.addWidget(self.graphics_view)
        
        # 操作按钮行
        action_layout = QHBoxLayout()
        
        self.add_crop_button = QPushButton("添加裁剪区域")
        apply_button_style(self.add_crop_button, "add_crop")
        action_layout.addWidget(self.add_crop_button)
        
        self.clear_crop_button = QPushButton("清除裁剪区域")
        apply_button_style(self.clear_crop_button, "default")
        action_layout.addWidget(self.clear_crop_button)
        
        self.custom_draw_button = QPushButton("自定义绘制")
        apply_button_style(self.custom_draw_button, "custom_draw")
        action_layout.addWidget(self.custom_draw_button)
        
        action_layout.addStretch()
        layout.addLayout(action_layout)
        
        return group
    
    def create_button_layout(self):
        """创建底部按钮布局"""
        layout = QHBoxLayout()
        layout.addStretch()
        
        self.cancel_button = QPushButton("取消")
        apply_button_style(self.cancel_button, "default")
        layout.addWidget(self.cancel_button)
        
        self.confirm_button = QPushButton("确认")
        apply_button_style(self.confirm_button, "start")
        self.confirm_button.setEnabled(False)
        layout.addWidget(self.confirm_button)
        
        return layout
    
    def setup_connections(self):
        """设置信号连接"""
        self.browse_image_button.clicked.connect(self.browse_image)
        self.shape_combo.currentTextChanged.connect(self.on_shape_changed)
        self.width_spinbox.valueChanged.connect(self.on_size_changed)
        self.height_spinbox.valueChanged.connect(self.on_size_changed)
        self.aspect_ratio_checkbox.toggled.connect(self.on_aspect_ratio_toggled)
        
        self.add_crop_button.clicked.connect(self.add_crop_region)
        self.clear_crop_button.clicked.connect(self.clear_crop_region)
        self.custom_draw_button.clicked.connect(self.start_custom_drawing)
        
        self.graphics_view.drawing_finished.connect(self.on_custom_drawing_finished)
        
        self.cancel_button.clicked.connect(self.reject)
        self.confirm_button.clicked.connect(self.confirm_selection)
    
    def browse_image(self):
        """浏览选择图片"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择图片", "", 
            "图片文件 (*.png *.jpg *.jpeg *.bmp *.gif *.tiff)"
        )
        
        if file_path and validate_image_path(file_path):
            self.load_image(file_path)
    
    def load_image(self, image_path: str):
        """加载图片到画布"""
        try:
            self.image_path = image_path
            pixmap = QPixmap(image_path)
            
            if pixmap.isNull():
                self.log_error(f"无法加载图片: {image_path}")
                return
            
            # 清除现有内容
            self.graphics_scene.clear()
            self.current_crop_item = None
            self.crop_region = None
            
            # 添加图片到场景
            self.image_item = QGraphicsPixmapItem(pixmap)
            self.graphics_scene.addItem(self.image_item)
            
            # 设置场景矩形
            self.graphics_scene.setSceneRect(self.image_item.boundingRect())
            
            # 适应视图
            self.graphics_view.fitInView(self.image_item, Qt.KeepAspectRatio)
            
            # 更新UI
            self.image_path_edit.setText(os.path.basename(image_path))
            self.image_path_edit.setStyleSheet("QLabel { color: #ECF0F1; }")
            self.add_crop_button.setEnabled(True)
            
            self.log_info(f"成功加载图片: {image_path}")
            
        except Exception as e:
            self.log_error(f"加载图片失败: {e}")
    
    def on_shape_changed(self):
        """形状改变处理"""
        shape_text = self.shape_combo.currentText()
        
        # 根据形状类型启用/禁用相关控件
        if shape_text == "自定义区域":
            self.width_spinbox.setEnabled(False)
            self.height_spinbox.setEnabled(False)
            self.aspect_ratio_checkbox.setEnabled(False)
            self.custom_draw_button.setEnabled(True)
        else:
            self.width_spinbox.setEnabled(True)
            self.height_spinbox.setEnabled(True)
            self.aspect_ratio_checkbox.setEnabled(True)
            self.custom_draw_button.setEnabled(False)
    
    def on_size_changed(self):
        """尺寸改变处理"""
        if self.aspect_ratio_checkbox.isChecked():
            sender = self.sender()
            if sender == self.width_spinbox:
                # 根据宽度调整高度
                width = self.width_spinbox.value()
                height = int(width * 3 / 4)  # 默认4:3比例
                self.height_spinbox.blockSignals(True)
                self.height_spinbox.setValue(height)
                self.height_spinbox.blockSignals(False)
            elif sender == self.height_spinbox:
                # 根据高度调整宽度
                height = self.height_spinbox.value()
                width = int(height * 4 / 3)  # 默认4:3比例
                self.width_spinbox.blockSignals(True)
                self.width_spinbox.setValue(width)
                self.width_spinbox.blockSignals(False)
    
    def on_aspect_ratio_toggled(self, checked):
        """宽高比选项切换处理"""
        if checked:
            self.on_size_changed()
    
    def add_crop_region(self):
        """添加裁剪区域"""
        if not self.image_item:
            return
        
        # 清除现有裁剪区域
        self.clear_crop_region()
        
        shape_text = self.shape_combo.currentText()
        width = self.width_spinbox.value()
        height = self.height_spinbox.value()
        
        # 计算居中位置
        image_rect = self.image_item.boundingRect()
        x = (image_rect.width() - width) / 2
        y = (image_rect.height() - height) / 2
        
        # 创建对应形状的图形项
        if shape_text == "矩形区域":
            graphics_item = QGraphicsRectItem(0, 0, width, height)
            shape_type = CropShapeType.RECTANGLE
        elif shape_text == "圆形区域":
            graphics_item = QGraphicsEllipseItem(0, 0, width, height)
            shape_type = CropShapeType.CIRCLE
        elif shape_text == "三角形区域":
            # 创建三角形多边形
            triangle_points = [
                QPointF(width / 2, 0),      # 顶点
                QPointF(0, height),         # 左下角
                QPointF(width, height)      # 右下角
            ]
            polygon = QPolygonF(triangle_points)
            graphics_item = QGraphicsPolygonItem(polygon)
            shape_type = CropShapeType.TRIANGLE
        elif shape_text == "菱形区域":
            # 创建菱形多边形
            diamond_points = [
                QPointF(width / 2, 0),          # 上
                QPointF(width, height / 2),     # 右
                QPointF(width / 2, height),     # 下
                QPointF(0, height / 2)          # 左
            ]
            polygon = QPolygonF(diamond_points)
            graphics_item = QGraphicsPolygonItem(polygon)
            shape_type = CropShapeType.DIAMOND
        else:
            return  # 自定义区域通过绘制创建
        
        # 设置位置
        graphics_item.setPos(x, y)
        
        # 创建交互式裁剪项
        self.current_crop_item = InteractiveCropItem(graphics_item, shape_type)
        
        # 添加到场景
        self.graphics_scene.addItem(graphics_item)
        
        # 启用确认按钮
        self.confirm_button.setEnabled(True)
        
        self.log_info(f"添加裁剪区域: {shape_text}")
    
    def clear_crop_region(self):
        """清除裁剪区域"""
        if self.current_crop_item:
            self.graphics_scene.removeItem(self.current_crop_item.graphics_item)
            self.current_crop_item = None
            self.crop_region = None
            self.confirm_button.setEnabled(False)
            
            self.log_info("清除裁剪区域")
    
    def start_custom_drawing(self):
        """开始自定义绘制"""
        if not self.image_item:
            return
        
        self.graphics_view.start_drawing()
        self.custom_draw_button.setText("完成绘制 (右键)")
        self.custom_draw_button.setEnabled(False)
        
        self.log_info("开始自定义绘制")
    
    def on_custom_drawing_finished(self, points):
        """自定义绘制完成处理"""
        if len(points) < 3:
            return
        
        # 清除现有裁剪区域
        self.clear_crop_region()
        
        # 创建自定义多边形
        polygon_points = [QPointF(x, y) for x, y in points]
        polygon = QPolygonF(polygon_points)
        graphics_item = QGraphicsPolygonItem(polygon)
        
        # 创建交互式裁剪项
        self.current_crop_item = InteractiveCropItem(graphics_item, CropShapeType.CUSTOM)
        
        # 设置自定义点
        self.current_crop_item.custom_points = points
        
        # 添加到场景
        self.graphics_scene.addItem(graphics_item)
        
        # 启用确认按钮
        self.confirm_button.setEnabled(True)
        
        # 重置按钮
        self.custom_draw_button.setText("自定义绘制")
        self.custom_draw_button.setEnabled(True)
        
        self.log_info(f"完成自定义绘制，点数: {len(points)}")
    
    def confirm_selection(self):
        """确认选择"""
        if self.current_crop_item:
            self.crop_region = self.current_crop_item.get_crop_region()
            
            # 如果是自定义形状，设置自定义点
            if hasattr(self.current_crop_item, 'custom_points'):
                self.crop_region.set_custom_points(self.current_crop_item.custom_points)
            
            self.crop_region_selected.emit(self.crop_region)
            self.accept()
            
            self.log_info(f"确认选择裁剪区域: {self.crop_region}")
    
    def get_selected_crop_region(self) -> Optional[CropRegion]:
        """获取选择的裁剪区域"""
        return self.crop_region
    
    def get_selected_image_path(self) -> Optional[str]:
        """获取选择的图片路径"""
        return self.image_path 