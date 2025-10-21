#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WebSocket管理器 - 实时推送任务状态，替代轮询机制
"""

import json
import threading
from typing import Dict, Set, Any
from flask_socketio import SocketIO, emit, join_room, leave_room

# 导入日志系统
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.logger import get_logger

logger = get_logger(__name__)


class WebSocketManager:
    """WebSocket管理器"""
    
    def __init__(self, socketio: SocketIO):
        self.socketio = socketio
        self.active_connections: Dict[str, Set[str]] = {}  # task_id -> set of session_ids
        self.task_status: Dict[str, Dict[str, Any]] = {}   # task_id -> status info
        
        logger.info("✅ WEBSOCKET MANAGER INITIALIZED")
    
    def register_task(self, task_id: str, session_id: str):
        """注册任务连接"""
        if task_id not in self.active_connections:
            self.active_connections[task_id] = set()
        
        self.active_connections[task_id].add(session_id)
        join_room(task_id, session=session_id)
        
        logger.debug(f"📱 TASK REGISTERED: {task_id} -> {session_id}")
    
    def unregister_task(self, task_id: str, session_id: str):
        """注销任务连接"""
        if task_id in self.active_connections:
            self.active_connections[task_id].discard(session_id)
            leave_room(task_id, session=session_id)
            
            if not self.active_connections[task_id]:
                del self.active_connections[task_id]
        
        logger.debug(f"📱 TASK UNREGISTERED: {task_id} -> {session_id}")
    
    def update_task_status(self, task_id: str, status: str, progress: int = 0, 
                          message: str = "", data: Dict[str, Any] = None):
        """更新任务状态并实时推送"""
        status_info = {
            'task_id': task_id,
            'status': status,
            'progress': progress,
            'message': message,
            'timestamp': time.time(),
            'data': data or {}
        }
        
        self.task_status[task_id] = status_info
        
        # 实时推送给所有连接的客户端
        if task_id in self.active_connections:
            self.socketio.emit('task_update', status_info, room=task_id)
            logger.debug(f"📡 STATUS PUSHED: {task_id} -> {status} ({progress}%)")
    
    def push_ai_progress(self, task_id: str, stage: str, progress: int):
        """推送AI处理进度"""
        self.update_task_status(
            task_id=task_id,
            status='ai_processing',
            progress=progress,
            message=f'AI处理中: {stage}',
            data={'stage': stage}
        )
    
    def push_completion(self, task_id: str, result: Dict[str, Any]):
        """推送任务完成"""
        self.update_task_status(
            task_id=task_id,
            status='completed',
            progress=100,
            message='处理完成',
            data=result
        )
    
    def push_error(self, task_id: str, error_message: str):
        """推送错误信息"""
        self.update_task_status(
            task_id=task_id,
            status='failed',
            progress=0,
            message=f'处理失败: {error_message}',
            data={'error': error_message}
        )


# 全局WebSocket管理器实例
websocket_manager = None

def init_websocket_manager(socketio: SocketIO):
    """初始化WebSocket管理器"""
    global websocket_manager
    websocket_manager = WebSocketManager(socketio)
    return websocket_manager
