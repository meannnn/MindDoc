#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
异步处理器 - 后台处理任务，提升用户体验
"""

import threading
import time
from typing import Dict, Any, Callable, Optional
from queue import Queue, Empty
from datetime import datetime

# 导入日志系统
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.logger import get_logger

logger = get_logger(__name__)


class AsyncProcessor:
    """异步任务处理器"""
    
    def __init__(self, max_workers: int = 3):
        self.max_workers = max_workers
        self.task_queue = Queue()
        self.workers = []
        self.running = False
        self.task_results: Dict[str, Dict[str, Any]] = {}
        
        logger.info(f"✅ ASYNC PROCESSOR INITIALIZED - Max workers: {max_workers}")
    
    def start(self):
        """启动异步处理器"""
        if self.running:
            return
        
        self.running = True
        
        # 启动工作线程
        for i in range(self.max_workers):
            worker = threading.Thread(target=self._worker, daemon=True)
            worker.start()
            self.workers.append(worker)
        
        logger.info(f"🚀 ASYNC PROCESSOR STARTED - {self.max_workers} workers")
    
    def stop(self):
        """停止异步处理器"""
        self.running = False
        
        # 等待所有工作线程结束
        for worker in self.workers:
            worker.join()
        
        self.workers.clear()
        logger.info("🛑 ASYNC PROCESSOR STOPPED")
    
    def submit_task(self, task_id: str, task_func: Callable, *args, **kwargs) -> str:
        """提交异步任务"""
        task = {
            'task_id': task_id,
            'func': task_func,
            'args': args,
            'kwargs': kwargs,
            'submitted_at': time.time(),
            'status': 'pending'
        }
        
        self.task_queue.put(task)
        self.task_results[task_id] = {
            'status': 'pending',
            'submitted_at': task['submitted_at'],
            'result': None,
            'error': None
        }
        
        logger.info(f"📋 TASK SUBMITTED: {task_id}")
        return task_id
    
    def get_task_result(self, task_id: str) -> Optional[Dict[str, Any]]:
        """获取任务结果"""
        return self.task_results.get(task_id)
    
    def is_task_complete(self, task_id: str) -> bool:
        """检查任务是否完成"""
        result = self.task_results.get(task_id)
        return result and result['status'] in ['completed', 'failed']
    
    def _worker(self):
        """工作线程"""
        while self.running:
            try:
                # 获取任务（超时1秒）
                task = self.task_queue.get(timeout=1)
                
                task_id = task['task_id']
                logger.info(f"🔄 PROCESSING TASK: {task_id}")
                
                # 更新任务状态
                self.task_results[task_id]['status'] = 'running'
                self.task_results[task_id]['started_at'] = time.time()
                
                try:
                    # 执行任务
                    result = task['func'](*task['args'], **task['kwargs'])
                    
                    # 任务成功
                    self.task_results[task_id].update({
                        'status': 'completed',
                        'completed_at': time.time(),
                        'result': result,
                        'duration': time.time() - self.task_results[task_id]['started_at']
                    })
                    
                    logger.info(f"✅ TASK COMPLETED: {task_id} ({self.task_results[task_id]['duration']:.2f}s)")
                    
                except Exception as e:
                    # 任务失败
                    self.task_results[task_id].update({
                        'status': 'failed',
                        'completed_at': time.time(),
                        'error': str(e),
                        'duration': time.time() - self.task_results[task_id]['started_at']
                    })
                    
                    logger.error(f"❌ TASK FAILED: {task_id} - {str(e)}")
                
                finally:
                    self.task_queue.task_done()
                    
            except Empty:
                # 队列为空，继续等待
                continue
            except Exception as e:
                logger.error(f"Worker thread error: {e}")
    
    def get_queue_stats(self) -> Dict[str, Any]:
        """获取队列统计信息"""
        return {
            'queue_size': self.task_queue.qsize(),
            'active_tasks': len([r for r in self.task_results.values() if r['status'] == 'running']),
            'completed_tasks': len([r for r in self.task_results.values() if r['status'] == 'completed']),
            'failed_tasks': len([r for r in self.task_results.values() if r['status'] == 'failed']),
            'pending_tasks': len([r for r in self.task_results.values() if r['status'] == 'pending'])
        }


# 全局异步处理器实例
async_processor = AsyncProcessor(max_workers=int(os.getenv('ASYNC_WORKERS', '3')))
