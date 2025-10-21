#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
内存管理器 - 防止内存泄漏和无限增长
"""

import time
import threading
from typing import Dict, Any, Optional
from datetime import datetime, timedelta

# 导入日志系统
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.logger import get_logger

logger = get_logger(__name__)


class MemoryManager:
    """内存管理器 - 防止内存泄漏"""
    
    def __init__(self, max_files: int = 100, ttl_seconds: int = 3600, cleanup_interval: int = 300):
        """
        初始化内存管理器
        
        Args:
            max_files: 最大保存文件数量
            ttl_seconds: 文件数据生存时间（秒）
            cleanup_interval: 清理检查间隔（秒）
        """
        self.max_files = max_files
        self.ttl_seconds = ttl_seconds
        self.cleanup_interval = cleanup_interval
        
        # 存储文件数据
        self.files: Dict[str, Dict[str, Any]] = {}
        self.access_times: Dict[str, float] = {}
        self.file_sizes: Dict[str, int] = {}
        
        # 线程锁
        self.lock = threading.Lock()
        
        # 启动清理线程
        self.cleanup_thread = threading.Thread(target=self._cleanup_loop, daemon=True)
        self.cleanup_thread.start()
        
        logger.info(f"✅ MEMORY MANAGER INITIALIZED - Max files: {max_files}, TTL: {ttl_seconds}s")
    
    def add_file(self, file_id: str, file_data: Dict[str, Any]) -> None:
        """添加文件数据"""
        with self.lock:
            current_time = time.time()
            
            # 存储文件数据
            self.files[file_id] = file_data
            self.access_times[file_id] = current_time
            
            # 计算数据大小
            data_size = len(str(file_data))
            self.file_sizes[file_id] = data_size
            
            logger.debug(f"📁 ADDED FILE: {file_id}, Size: {data_size} bytes")
            
            # 检查是否需要清理
            if len(self.files) > self.max_files:
                self._evict_oldest_files()
    
    def get_file(self, file_id: str) -> Optional[Dict[str, Any]]:
        """获取文件数据"""
        with self.lock:
            if file_id in self.files:
                # 更新访问时间
                self.access_times[file_id] = time.time()
                return self.files[file_id]
            return None
    
    def remove_file(self, file_id: str) -> bool:
        """删除文件数据"""
        with self.lock:
            if file_id in self.files:
                del self.files[file_id]
                del self.access_times[file_id]
                del self.file_sizes[file_id]
                logger.info(f"🗑️ REMOVED FILE: {file_id}")
                return True
            return False
    
    def _cleanup_expired_files(self) -> int:
        """清理过期文件"""
        current_time = time.time()
        expired_files = []
        
        for file_id, access_time in self.access_times.items():
            if current_time - access_time > self.ttl_seconds:
                expired_files.append(file_id)
        
        # 删除过期文件
        for file_id in expired_files:
            self.remove_file(file_id)
        
        if expired_files:
            logger.info(f"🧹 CLEANED UP {len(expired_files)} expired files")
        
        return len(expired_files)
    
    def _evict_oldest_files(self) -> int:
        """淘汰最久未使用的文件"""
        if len(self.files) <= self.max_files:
            return 0
        
        # 按访问时间排序
        sorted_files = sorted(
            self.access_times.items(),
            key=lambda x: x[1]
        )
        
        # 删除最旧的20%文件
        to_remove = max(1, int(self.max_files * 0.2))
        removed_count = 0
        
        for file_id, _ in sorted_files[:to_remove]:
            if self.remove_file(file_id):
                removed_count += 1
        
        if removed_count > 0:
            logger.info(f"🔄 EVICTED {removed_count} oldest files")
        
        return removed_count
    
    def _cleanup_loop(self) -> None:
        """清理循环线程"""
        while True:
            try:
                time.sleep(self.cleanup_interval)
                
                with self.lock:
                    expired_count = self._cleanup_expired_files()
                    
                    # 如果还有太多文件，继续淘汰
                    if len(self.files) > self.max_files:
                        self._evict_oldest_files()
                
                # 记录内存使用情况
                if expired_count > 0 or len(self.files) > self.max_files * 0.8:
                    self._log_memory_stats()
                    
            except Exception as e:
                logger.error(f"清理线程异常: {e}")
    
    def _log_memory_stats(self) -> None:
        """记录内存使用统计"""
        total_files = len(self.files)
        total_size = sum(self.file_sizes.values())
        
        logger.info(f"📊 MEMORY STATS: Files: {total_files}/{self.max_files}, "
                   f"Size: {total_size/1024/1024:.2f}MB")
    
    def get_stats(self) -> Dict[str, Any]:
        """获取内存使用统计"""
        with self.lock:
            total_size = sum(self.file_sizes.values())
            oldest_file = min(self.access_times.items(), key=lambda x: x[1]) if self.access_times else None
            
            return {
                'total_files': len(self.files),
                'max_files': self.max_files,
                'total_size_mb': total_size / 1024 / 1024,
                'oldest_file_age': time.time() - oldest_file[1] if oldest_file else 0,
                'memory_usage_percent': (len(self.files) / self.max_files) * 100
            }
    
    def force_cleanup(self) -> Dict[str, int]:
        """强制清理所有过期文件"""
        with self.lock:
            expired_count = self._cleanup_expired_files()
            evicted_count = self._evict_oldest_files()
            
            logger.info(f"🧹 FORCE CLEANUP: Removed {expired_count} expired, "
                       f"Evicted {evicted_count} oldest")
            
            return {
                'expired_removed': expired_count,
                'oldest_evicted': evicted_count,
                'total_removed': expired_count + evicted_count
            }


# 全局内存管理器实例
memory_manager = MemoryManager(
    max_files=int(os.getenv('MAX_MEMORY_FILES', '100')),
    ttl_seconds=int(os.getenv('FILE_TTL_SECONDS', '3600')),
    cleanup_interval=int(os.getenv('CLEANUP_INTERVAL', '300'))
)
