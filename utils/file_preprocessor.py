#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件预处理器 - 并行处理文件上传和验证，提升处理速度
"""

import threading
import time
from typing import Dict, Any, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed

# 导入日志系统
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.logger import get_logger

logger = get_logger(__name__)


class FilePreprocessor:
    """文件预处理器"""
    
    def __init__(self, max_workers: int = 2):
        self.max_workers = max_workers
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.processing_cache: Dict[str, Dict[str, Any]] = {}
        
        logger.info(f"✅ FILE PREPROCESSOR INITIALIZED - Max workers: {max_workers}")
    
    def process_file_async(self, file_content: bytes, filename: str, 
                          file_handler, deduplicator) -> Dict[str, Any]:
        """异步处理文件上传和验证"""
        
        # 检查是否正在处理
        file_hash = deduplicator.calculate_file_hash(file_content)
        if file_hash in self.processing_cache:
            return self.processing_cache[file_hash]
        
        # 并行执行多个任务
        futures = {}
        
        # 任务1：文件去重检查
        futures['dedup'] = self.executor.submit(
            self._check_deduplication, file_content, filename, deduplicator
        )
        
        # 任务2：文件验证
        futures['validation'] = self.executor.submit(
            self._validate_file, file_content, filename
        )
        
        # 任务3：文本提取准备
        futures['text_prep'] = self.executor.submit(
            self._prepare_text_extraction, file_content
        )
        
        # 等待所有任务完成
        results = {}
        for task_name, future in futures.items():
            try:
                results[task_name] = future.result(timeout=10)  # 10秒超时
            except Exception as e:
                logger.error(f"Task {task_name} failed: {e}")
                results[task_name] = {'success': False, 'error': str(e)}
        
        # 合并结果
        final_result = {
            'success': all(r.get('success', False) for r in results.values()),
            'results': results,
            'processing_time': time.time()
        }
        
        # 缓存结果
        self.processing_cache[file_hash] = final_result
        
        logger.info(f"📁 FILE PREPROCESSED: {filename} - {final_result['success']}")
        return final_result
    
    def _check_deduplication(self, file_content: bytes, filename: str, deduplicator) -> Dict[str, Any]:
        """检查文件去重"""
        try:
            is_duplicate, cached_info = deduplicator.is_file_duplicate(file_content, filename)
            return {
                'success': True,
                'is_duplicate': is_duplicate,
                'cached_info': cached_info
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _validate_file(self, file_content: bytes, filename: str) -> Dict[str, Any]:
        """验证文件"""
        try:
            # 基本验证
            if len(file_content) == 0:
                return {'success': False, 'error': '文件为空'}
            
            if len(file_content) > 10 * 1024 * 1024:  # 10MB限制
                return {'success': False, 'error': '文件过大'}
            
            # 检查文件扩展名
            if not filename.lower().endswith(('.docx', '.doc')):
                return {'success': False, 'error': '不支持的文件格式'}
            
            return {
                'success': True,
                'file_size': len(file_content),
                'filename': filename
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _prepare_text_extraction(self, file_content: bytes) -> Dict[str, Any]:
        """准备文本提取"""
        try:
            # 预检查文件结构
            if file_content.startswith(b'PK'):  # ZIP格式（DOCX）
                return {'success': True, 'format': 'docx'}
            elif file_content.startswith(b'\xd0\xcf\x11\xe0'):  # OLE格式（DOC）
                return {'success': True, 'format': 'doc'}
            else:
                return {'success': False, 'error': '未知文件格式'}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def cleanup_cache(self, max_age: int = 3600):
        """清理过期缓存"""
        current_time = time.time()
        expired_keys = []
        
        for file_hash, cache_data in self.processing_cache.items():
            if current_time - cache_data.get('processing_time', 0) > max_age:
                expired_keys.append(file_hash)
        
        for key in expired_keys:
            del self.processing_cache[key]
        
        if expired_keys:
            logger.info(f"🧹 CLEANED UP {len(expired_keys)} expired file caches")
        
        return len(expired_keys)
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """获取缓存统计"""
        return {
            'cached_files': len(self.processing_cache),
            'max_workers': self.max_workers
        }


# 全局文件预处理器实例
file_preprocessor = FilePreprocessor(max_workers=int(os.getenv('FILE_PREPROCESSOR_WORKERS', '2')))
