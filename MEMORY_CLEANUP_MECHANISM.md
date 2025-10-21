# 内存清理机制说明

## 🎯 作用说明

内存清理机制是为了解决当前系统中的一个**严重问题**：内存无限增长导致的内存泄漏。

## 🚨 当前问题

### 原始问题
```python
# 之前的实现
uploaded_files = {}  # 这个字典会无限增长！

# 每次用户上传文件都会添加数据，但从不删除
uploaded_files[file_id] = {
    'file_path': '...',
    'text_content': '...',  # 可能很大
    'result': '...',        # AI生成的内容，可能很大
    'cached_data': {...},   # 缓存数据
    'ai_response': {...},   # 完整的AI响应
}
```

### 问题影响
- **内存耗尽**：服务器内存被占满
- **系统崩溃**：服务无法响应
- **性能下降**：内存不足导致系统变慢
- **数据冗余**：同一文件可能被多次存储

## 💡 内存清理机制的作用

### 1. **自动清理过期数据**
- **TTL机制**：文件数据1小时后自动过期
- **定时清理**：每5分钟检查一次过期文件
- **自动删除**：过期文件自动从内存中删除

### 2. **LRU缓存淘汰**
- **容量限制**：最多保存100个文件
- **LRU策略**：删除最久未使用的文件
- **智能淘汰**：当超过容量时，删除最旧的20%文件

### 3. **内存使用监控**
- **实时统计**：监控内存使用情况
- **自动告警**：内存使用过高时自动清理
- **性能指标**：提供详细的内存使用报告

## 🔧 技术实现

### 核心组件
```python
class MemoryManager:
    def __init__(self, max_files=100, ttl_seconds=3600):
        self.max_files = max_files      # 最大文件数
        self.ttl_seconds = ttl_seconds  # 生存时间
        self.files = {}                 # 文件数据
        self.access_times = {}          # 访问时间
        self.file_sizes = {}            # 文件大小
```

### 自动清理线程
```python
def _cleanup_loop(self):
    """后台清理线程"""
    while True:
        time.sleep(300)  # 每5分钟检查一次
        self._cleanup_expired_files()  # 清理过期文件
        if len(self.files) > self.max_files:
            self._evict_oldest_files()  # 淘汰旧文件
```

### 智能淘汰策略
```python
def _evict_oldest_files(self):
    """淘汰最久未使用的文件"""
    # 按访问时间排序
    sorted_files = sorted(self.access_times.items(), key=lambda x: x[1])
    
    # 删除最旧的20%文件
    to_remove = int(self.max_files * 0.2)
    for file_id, _ in sorted_files[:to_remove]:
        self.remove_file(file_id)
```

## 📊 监控和管理

### 内存统计API
```bash
# 查看内存使用情况
GET /memory_stats

# 响应示例
{
    "success": true,
    "memory_stats": {
        "total_files": 45,
        "max_files": 100,
        "total_size_mb": 12.5,
        "oldest_file_age": 1800,
        "memory_usage_percent": 45.0
    }
}
```

### 手动清理API
```bash
# 手动清理内存
POST /cleanup_memory

# 响应示例
{
    "success": true,
    "cleanup_result": {
        "expired_removed": 5,
        "oldest_evicted": 10,
        "total_removed": 15
    },
    "message": "清理完成，删除了 15 个文件"
}
```

## 🎯 优化效果

### 内存使用优化
- **防止泄漏**：自动清理过期数据
- **容量控制**：限制最大文件数量
- **智能淘汰**：优先删除不常用的数据

### 性能提升
- **内存稳定**：避免内存无限增长
- **响应速度**：减少内存压力
- **系统稳定**：防止内存耗尽崩溃

### 用户体验
- **透明操作**：用户无感知的自动清理
- **数据安全**：重要数据不会被误删
- **性能稳定**：系统响应速度保持稳定

## 🔍 配置选项

### 环境变量配置
```bash
# 最大文件数量
MAX_MEMORY_FILES=100

# 文件生存时间（秒）
FILE_TTL_SECONDS=3600

# 清理检查间隔（秒）
CLEANUP_INTERVAL=300
```

### 运行时调整
```python
# 获取当前统计
stats = memory_manager.get_stats()

# 手动清理
result = memory_manager.force_cleanup()

# 添加文件（自动管理）
memory_manager.add_file(file_id, file_data)
```

## 📈 监控指标

### 关键指标
- **文件数量**：当前存储的文件数量
- **内存使用**：总内存使用量（MB）
- **使用率**：内存使用百分比
- **最旧文件**：最旧文件的年龄

### 告警阈值
- **文件数量 > 80%**：接近容量限制
- **内存使用 > 100MB**：内存使用过高
- **最旧文件 > 2小时**：可能存在清理问题

## 🚀 使用示例

### 正常使用
```python
# 添加文件（自动管理内存）
uploaded_files[file_id] = file_data

# 获取文件（自动更新访问时间）
file_data = uploaded_files[file_id]

# 检查文件是否存在
if file_id in uploaded_files:
    # 文件存在
    pass
```

### 监控使用
```python
# 查看内存统计
stats = memory_manager.get_stats()
print(f"当前文件数: {stats['total_files']}")
print(f"内存使用: {stats['total_size_mb']:.2f}MB")

# 手动清理
if stats['memory_usage_percent'] > 80:
    result = memory_manager.force_cleanup()
    print(f"清理了 {result['total_removed']} 个文件")
```

## 总结

内存清理机制通过以下方式解决内存问题：

✅ **自动清理**：过期文件自动删除
✅ **容量控制**：限制最大文件数量  
✅ **智能淘汰**：LRU策略删除旧文件
✅ **实时监控**：提供内存使用统计
✅ **手动管理**：支持手动清理操作
✅ **透明操作**：用户无感知的自动管理

这个机制确保了系统的内存使用稳定，防止内存泄漏，提升系统性能和稳定性。
