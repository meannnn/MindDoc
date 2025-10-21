#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件去重系统 - 避免重复上传和处理相同文件
"""

import hashlib
import os
import time
from typing import Dict, Any, Optional, Tuple
from datetime import datetime, timedelta

# 导入日志系统
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.logger import get_logger

logger = get_logger(__name__)


class FileDeduplicator:
    """文件去重系统"""
    
    def __init__(self, cache_ttl: int = 86400):  # 24小时缓存
        """
        初始化文件去重系统
        
        Args:
            cache_ttl: 缓存生存时间（秒）
        """
        self.cache_ttl = cache_ttl
        self.file_cache: Dict[str, Dict[str, Any]] = {}  # 文件哈希 -> 文件信息
        self.access_times: Dict[str, float] = {}  # 文件哈希 -> 最后访问时间
        
        logger.info(f"✅ FILE DEDUPLICATOR INITIALIZED - Cache TTL: {cache_ttl}s")
    
    def calculate_file_hash(self, file_content: bytes) -> str:
        """
        计算文件内容的哈希值
        
        Args:
            file_content: 文件内容
            
        Returns:
            str: 文件哈希值
        """
        # 使用SHA-256计算文件哈希
        hash_obj = hashlib.sha256()
        hash_obj.update(file_content)
        return hash_obj.hexdigest()
    
    def is_file_duplicate(self, file_content: bytes, filename: str) -> Tuple[bool, Optional[Dict[str, Any]]]:
        """
        检查文件是否为重复文件
        
        Args:
            file_content: 文件内容
            filename: 文件名
            
        Returns:
            Tuple[bool, Optional[Dict]]: (是否重复, 已存在文件信息)
        """
        file_hash = self.calculate_file_hash(file_content)
        
        # 检查缓存中是否存在
        if file_hash in self.file_cache:
            cached_info = self.file_cache[file_hash]
            
            # 检查缓存是否过期
            if time.time() - self.access_times[file_hash] < self.cache_ttl:
                # 更新访问时间
                self.access_times[file_hash] = time.time()
                
                logger.info(f"🔄 DUPLICATE FILE DETECTED: {filename} (Hash: {file_hash[:16]}...)")
                return True, cached_info
            else:
                # 缓存过期，删除
                del self.file_cache[file_hash]
                del self.access_times[file_hash]
                logger.debug(f"🗑️ EXPIRED CACHE REMOVED: {file_hash[:16]}...")
        
        return False, None
    
    def add_file_to_cache(self, file_hash: str, file_info: Dict[str, Any]) -> None:
        """
        将文件信息添加到缓存
        
        Args:
            file_hash: 文件哈希
            file_info: 文件信息
        """
        current_time = time.time()
        
        self.file_cache[file_hash] = file_info
        self.access_times[file_hash] = current_time
        
        logger.debug(f"📁 FILE ADDED TO CACHE: {file_info.get('original_filename', 'unknown')} "
                    f"(Hash: {file_hash[:16]}...)")
    
    def get_cached_file_info(self, file_hash: str) -> Optional[Dict[str, Any]]:
        """
        获取缓存的文件信息
        
        Args:
            file_hash: 文件哈希
            
        Returns:
            Optional[Dict]: 文件信息
        """
        if file_hash in self.file_cache:
            # 更新访问时间
            self.access_times[file_hash] = time.time()
            return self.file_cache[file_hash]
        return None
    
    def cleanup_expired_cache(self) -> int:
        """
        清理过期的缓存
        
        Returns:
            int: 清理的文件数量
        """
        current_time = time.time()
        expired_hashes = []
        
        for file_hash, access_time in self.access_times.items():
            if current_time - access_time > self.cache_ttl:
                expired_hashes.append(file_hash)
        
        # 删除过期缓存
        for file_hash in expired_hashes:
            del self.file_cache[file_hash]
            del self.access_times[file_hash]
        
        if expired_hashes:
            logger.info(f"🧹 CLEANED UP {len(expired_hashes)} expired file caches")
        
        return len(expired_hashes)
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """
        获取缓存统计信息
        
        Returns:
            Dict: 缓存统计
        """
        current_time = time.time()
        active_files = 0
        expired_files = 0
        
        for access_time in self.access_times.values():
            if current_time - access_time < self.cache_ttl:
                active_files += 1
            else:
                expired_files += 1
        
        return {
            'total_cached_files': len(self.file_cache),
            'active_files': active_files,
            'expired_files': expired_files,
            'cache_ttl_hours': self.cache_ttl / 3600
        }
    
    def process_file_upload(self, file_content: bytes, filename: str) -> Dict[str, Any]:
        """
        处理文件上传，实现去重逻辑
        
        Args:
            file_content: 文件内容
            filename: 文件名
            
        Returns:
            Dict: 处理结果
        """
        file_hash = self.calculate_file_hash(file_content)
        
        # 检查是否为重复文件
        is_duplicate, cached_info = self.is_file_duplicate(file_content, filename)
        
        if is_duplicate:
            # 返回缓存的文件信息
            return {
                'success': True,
                'is_duplicate': True,
                'file_id': cached_info['file_id'],
                'original_filename': cached_info['original_filename'],
                'file_hash': file_hash,
                'cached_info': cached_info,
                'message': f'文件 "{filename}" 已存在，直接使用缓存结果'
            }
        else:
            # 新文件，需要处理
            return {
                'success': True,
                'is_duplicate': False,
                'file_hash': file_hash,
                'message': f'新文件 "{filename}"，需要上传和处理'
            }
    
    def update_file_cache(self, file_hash: str, file_info: Dict[str, Any]) -> None:
        """
        更新文件缓存信息
        
        Args:
            file_hash: 文件哈希
            file_info: 文件信息
        """
        if file_hash in self.file_cache:
            # 更新现有缓存
            self.file_cache[file_hash].update(file_info)
            self.access_times[file_hash] = time.time()
            logger.debug(f"🔄 CACHE UPDATED: {file_hash[:16]}...")
        else:
            # 添加新缓存
            self.add_file_to_cache(file_hash, file_info)


# 全局文件去重器实例
file_deduplicator = FileDeduplicator(
    cache_ttl=int(os.getenv('FILE_CACHE_TTL', '86400'))  # 24小时
)
