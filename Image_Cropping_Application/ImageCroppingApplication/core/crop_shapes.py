# -*- coding: utf-8 -*-
"""
裁剪形状定义模块
Crop Shapes Module

Author: MiemieY
Date: 2025.01.14

Description:
    定义各种裁剪形状类型和裁剪区域类
"""

from enum import Enum
from typing import Tuple, Optional
import math


class CropShapeType(Enum):
    """裁剪形状类型枚举"""
    RECTANGLE = "rectangle"      # 矩形
    CIRCLE = "circle"           # 圆形
    TRIANGLE = "triangle"       # 三角形
    DIAMOND = "diamond"         # 菱形
    CUSTOM = "custom"           # 自定义形状


class CropRegion:
    """
    裁剪区域类
    定义裁剪的位置、大小和形状
    """
    
    def __init__(self, 
                 x: int = 0, 
                 y: int = 0, 
                 width: int = 100, 
                 height: int = 100,
                 shape_type: CropShapeType = CropShapeType.RECTANGLE):
        """
        初始化裁剪区域
        
        Args:
            x (int): 左上角X坐标
            y (int): 左上角Y坐标
            width (int): 宽度
            height (int): 高度
            shape_type (CropShapeType): 裁剪形状类型
        """
        self.x = max(0, x)
        self.y = max(0, y)
        self.width = max(1, width)
        self.height = max(1, height)
        self.shape_type = shape_type
        self._custom_points = []
    
    @property
    def left(self) -> int:
        """左边界"""
        return self.x
    
    @property
    def top(self) -> int:
        """上边界"""
        return self.y
    
    @property
    def right(self) -> int:
        """右边界"""
        return self.x + self.width
    
    @property
    def bottom(self) -> int:
        """下边界"""
        return self.y + self.height
    
    @property
    def center_x(self) -> int:
        """中心X坐标"""
        return self.x + self.width // 2
    
    @property
    def center_y(self) -> int:
        """中心Y坐标"""
        return self.y + self.height // 2
    
    @property
    def center(self) -> Tuple[int, int]:
        """中心点坐标"""
        return (self.center_x, self.center_y)
    
    def set_position(self, x: int, y: int):
        """
        设置位置
        
        Args:
            x (int): X坐标
            y (int): Y坐标
        """
        self.x = max(0, x)
        self.y = max(0, y)
    
    def set_size(self, width: int, height: int):
        """
        设置大小
        
        Args:
            width (int): 宽度
            height (int): 高度
        """
        self.width = max(1, width)
        self.height = max(1, height)
    
    def set_custom_points(self, points: list):
        """
        设置自定义形状的点集合
        
        Args:
            points (list): 点坐标列表 [(x1, y1), (x2, y2), ...]
        """
        if self.shape_type == CropShapeType.CUSTOM:
            self._custom_points = points.copy() if points else []
    
    def get_custom_points(self) -> list:
        """
        获取自定义形状的点集合
        
        Returns:
            list: 点坐标列表
        """
        return self._custom_points.copy()
    
    def contains_point(self, px: int, py: int) -> bool:
        """
        检查点是否在裁剪区域内
        
        Args:
            px (int): 点X坐标
            py (int): 点Y坐标
        
        Returns:
            bool: 点是否在区域内
        """
        try:
            if self.shape_type == CropShapeType.RECTANGLE:
                return self._point_in_rectangle(px, py)
            elif self.shape_type == CropShapeType.CIRCLE:
                return self._point_in_circle(px, py)
            elif self.shape_type == CropShapeType.TRIANGLE:
                return self._point_in_triangle(px, py)
            elif self.shape_type == CropShapeType.DIAMOND:
                return self._point_in_diamond(px, py)
            elif self.shape_type == CropShapeType.CUSTOM:
                return self._point_in_custom_shape(px, py)
            else:
                return False
        except Exception:
            return False
    
    def _point_in_rectangle(self, px: int, py: int) -> bool:
        """检查点是否在矩形内"""
        return (self.left <= px <= self.right and 
                self.top <= py <= self.bottom)
    
    def _point_in_circle(self, px: int, py: int) -> bool:
        """检查点是否在圆形内"""
        # 使用椭圆公式
        dx = px - self.center_x
        dy = py - self.center_y
        rx = self.width / 2
        ry = self.height / 2
        
        return (dx * dx) / (rx * rx) + (dy * dy) / (ry * ry) <= 1
    
    def _point_in_triangle(self, px: int, py: int) -> bool:
        """检查点是否在三角形内（等腰三角形，顶点在上方）"""
        # 三角形顶点
        top = (self.center_x, self.top)
        bottom_left = (self.left, self.bottom)
        bottom_right = (self.right, self.bottom)
        
        return self._point_in_triangle_vertices(px, py, top, bottom_left, bottom_right)
    
    def _point_in_diamond(self, px: int, py: int) -> bool:
        """检查点是否在菱形内"""
        # 菱形四个顶点
        top = (self.center_x, self.top)
        right = (self.right, self.center_y)
        bottom = (self.center_x, self.bottom)
        left = (self.left, self.center_y)
        
        # 检查点是否在四个三角形中的任何一个
        return (self._point_in_triangle_vertices(px, py, top, right, (self.center_x, self.center_y)) or
                self._point_in_triangle_vertices(px, py, right, bottom, (self.center_x, self.center_y)) or
                self._point_in_triangle_vertices(px, py, bottom, left, (self.center_x, self.center_y)) or
                self._point_in_triangle_vertices(px, py, left, top, (self.center_x, self.center_y)))
    
    def _point_in_custom_shape(self, px: int, py: int) -> bool:
        """检查点是否在自定义形状内（使用射线法）"""
        if len(self._custom_points) < 3:
            return False
        
        return self._point_in_polygon(px, py, self._custom_points)
    
    @staticmethod
    def _point_in_triangle_vertices(px: int, py: int, v1: Tuple[int, int], 
                                   v2: Tuple[int, int], v3: Tuple[int, int]) -> bool:
        """使用重心坐标检查点是否在三角形内"""
        try:
            x1, y1 = v1
            x2, y2 = v2
            x3, y3 = v3
            
            # 计算重心坐标
            denom = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
            if abs(denom) < 1e-10:  # 避免除零
                return False
            
            a = ((y2 - y3) * (px - x3) + (x3 - x2) * (py - y3)) / denom
            b = ((y3 - y1) * (px - x3) + (x1 - x3) * (py - y3)) / denom
            c = 1 - a - b
            
            return a >= 0 and b >= 0 and c >= 0
        except Exception:
            return False
    
    @staticmethod
    def _point_in_polygon(px: int, py: int, vertices: list) -> bool:
        """使用射线法检查点是否在多边形内"""
        try:
            n = len(vertices)
            inside = False
            
            p1x, p1y = vertices[0]
            for i in range(1, n + 1):
                p2x, p2y = vertices[i % n]
                
                if py > min(p1y, p2y):
                    if py <= max(p1y, p2y):
                        if px <= max(p1x, p2x):
                            if p1y != p2y:
                                xinters = (py - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                            if p1x == p2x or px <= xinters:
                                inside = not inside
                
                p1x, p1y = p2x, p2y
            
            return inside
        except Exception:
            return False
    
    def get_bounding_rect(self) -> Tuple[int, int, int, int]:
        """
        获取边界矩形
        
        Returns:
            Tuple[int, int, int, int]: (x, y, width, height)
        """
        return (self.x, self.y, self.width, self.height)
    
    def __str__(self) -> str:
        """字符串表示"""
        return (f"CropRegion(x={self.x}, y={self.y}, "
                f"width={self.width}, height={self.height}, "
                f"shape={self.shape_type.value})")
    
    def __repr__(self) -> str:
        """详细字符串表示"""
        return self.__str__() 