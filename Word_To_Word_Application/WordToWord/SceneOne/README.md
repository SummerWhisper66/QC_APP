# 场景一模块 (SceneOne)

## 概述

场景一模块负责处理简单一级标题匹配的文档合并场景。在这种场景中，源文件名直接对应目标文档中的一级标题。

## 场景特征

- **文件名模式**: 文件名直接对应标题名称，不包含复杂的前缀后缀结构
- **匹配方式**: 文件名 → 一级标题
- **示例**: `Factory Large Goods.docx` → `Factory Large Goods` 标题

## 模块结构

### 1. SceneOneDetector (scene_one_detector.py)
负责检测是否为场景一的文档结构。

**主要功能**:
- `detect()`: 检测文件名模式是否符合场景一特征
- `get_file_matching_info()`: 生成文件匹配信息

**检测逻辑**:
- 分析文件名中下划线的使用模式
- 如果70%以上的文件都是简单模式（无下划线或不符合复杂模式），则判定为场景一

### 2. SceneOneProcessor (scene_one_processor.py)
场景一的主处理器，协调整个处理流程。

**主要功能**:
- `can_handle()`: 检查是否可以处理为场景一
- `get_preview_info()`: 获取预览信息
- `process_files()`: 批量处理文件
- `_process_single_file()`: 处理单个文件

**处理流程**:
1. 检测场景类型
2. 获取文件匹配信息
3. 检查并创建缺失标题
4. 逐个处理文件
5. 返回处理结果

### 3. SceneOneMerger (scene_one_merger.py)
负责场景一的内容合并逻辑。

**主要功能**:
- `check_missing_titles()`: 检查缺失的一级标题
- `create_missing_titles()`: 创建缺失的标题
- `insert_content()`: 插入表格内容到指定位置
- `_find_primary_header_insertion_point()`: 查找一级标题插入点

**合并策略**:
- 精确匹配标题名称
- 支持模糊匹配作为备选
- 自动创建缺失的一级标题
- 在文档末尾插入新标题（如果找不到匹配位置）

## 与核心模块的集成

### 在 ScenarioDetector 中的集成
```python
from ..SceneOne.scene_one_detector import SceneOneDetector

class ScenarioDetector:
    def __init__(self):
        self.scene_one_detector = SceneOneDetector()
    
    def _detect_scenario_one(self, file_names, target_headers):
        return self.scene_one_detector.detect(file_names, target_headers)
```

### 在 ContentMerger 中的集成
```python
from ..SceneOne.scene_one_merger import SceneOneMerger

class ContentMerger:
    def __init__(self):
        self.scene_one_merger = SceneOneMerger(self)
```

### 在 DocumentProcessor 中的集成
```python
from ..SceneOne.scene_one_processor import SceneOneProcessor

class DocumentProcessor:
    def __init__(self):
        self.scene_one_processor = SceneOneProcessor(self.table_extractor, self.content_merger)
```

## 优势

1. **模块化设计**: 场景一的逻辑完全独立，便于维护和测试
2. **清晰的职责分离**: 检测、处理、合并各司其职
3. **易于扩展**: 可以独立添加新功能而不影响其他场景
4. **代码复用**: 核心功能可以被其他模块复用
5. **测试友好**: 每个模块都可以独立测试

## 使用示例

```python
from WordToWord.SceneOne import SceneOneDetector, SceneOneProcessor, SceneOneMerger

# 检测场景
detector = SceneOneDetector()
is_scene_one = detector.detect(file_names, target_headers)

# 处理文件
processor = SceneOneProcessor(table_extractor, content_merger)
results = processor.process_files(source_files, extraction_results, target_headers)

# 合并内容
merger = SceneOneMerger(content_merger)
success = merger.insert_content(table_data, target_location, target_headers)
```

## 注意事项

1. 场景一模块依赖于核心模块的基础功能（如表格提取、文档操作等）
2. 模块间的通信通过标准接口进行，保持松耦合
3. 错误处理和日志记录遵循应用程序的统一标准
4. 所有公共接口都有完整的类型注解和文档字符串
