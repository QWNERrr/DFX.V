import aiosqlite
import logging
import os
from contextlib import asynccontextmanager
from typing import Optional, List, Dict, Any

logger = logging.getLogger(__name__)

class DatabaseManager:
    """
    مدير قاعدة البيانات المركزي
    - يدير الاتصال بطريقة آمنة
    - يوفر دوال مساعدة للـ CRUD operations
    - يتعامل مع الأخطاء تلقائياً
    """
    
    def __init__(self, db_path: str = 'data/rox-d.db'):
        self.db_path = db_path
        self.db: Optional[aiosqlite.Connection] = None
        self._ensure_data_dir()
    
    def _ensure_data_dir(self):
        """التأكد من وجود مجلد البيانات"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
    
    async def initialize(self):
        """
        تهيئة قاعدة البيانات
        - فتح الاتصال
        - تشغيل الـ Schema
        """
        try:
            self.db = await aiosqlite.connect(self.db_path)
            # تفعيل Foreign Keys
            await self.db.execute('PRAGMA foreign_keys = ON')
            logger.info(f"✅ Database initialized: {self.db_path}")
            await self.create_tables()
        except Exception as e:
            logger.error(f"❌ Failed to initialize database: {e}")
            raise
    
    async def close(self):
        """إغلاق الاتصال بأمان"""
        if self.db:
            await self.db.close()
            logger.info("✅ Database connection closed")
    
    async def create_tables(self):
        """إنشاء الجداول تلقائياً عند البداية"""
        try:
            # جدول المستخدمين
            await self.db.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # جدول سجل الأوامر (Audit Log)
            await self.db.execute('''
                CREATE TABLE IF NOT EXISTS command_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    command TEXT NOT NULL,
                    args TEXT,
                    success BOOLEAN DEFAULT 1,
                    error_message TEXT,
                    executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(user_id)
                )
            ''')
            
            # جدول بيانات اللاعبين (للعبة Red Dead Online)
            await self.db.execute('''
                CREATE TABLE IF NOT EXISTS player_data (
                    player_id INTEGER PRIMARY KEY,
                    user_id INTEGER NOT NULL UNIQUE,
                    character_name TEXT,
                    level INTEGER DEFAULT 1,
                    money INTEGER DEFAULT 0,
                    last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(user_id)
                )
            ''')
            
            # جدول الأحداث (Events)
            await self.db.execute('''
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type TEXT NOT NULL,
                    description TEXT,
                    user_id INTEGER,
                    data TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(user_id)
                )
            ''')
            
            await self.db.commit()
            logger.info("✅ Database tables created/verified")
        except Exception as e:
            logger.error(f"❌ Failed to create tables: {e}")
            raise
    
    @asynccontextmanager
    async def get_connection(self):
        """
        Context manager للحصول على الاتصال بأمان
        
        الاستخدام:
            async with db.get_connection() as conn:
                await conn.execute(...)
        """
        if not self.db:
            raise RuntimeError("Database not initialized. Call await db.initialize() first")
        try:
            yield self.db
        except Exception as e:
            logger.error(f"❌ Database error: {e}")
            raise
    
    async def add_user(self, user_id: int, username: str) -> bool:
        """إضافة مستخدم جديد"""
        try:
            async with self.get_connection() as db:
                await db.execute(
                    'INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)',
                    (user_id, username)
                )
                await db.commit()
            logger.info(f"✅ User added: {username} ({user_id})")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to add user: {e}")
            return False
    
    async def get_user(self, user_id: int) -> Optional[Dict[str, Any]]:
        """الحصول على بيانات مستخدم"""
        try:
            async with self.get_connection() as db:
                db.row_factory = aiosqlite.Row
                async with db.execute(
                    'SELECT * FROM users WHERE user_id = ?',
                    (user_id,)
                ) as cursor:
                    row = await cursor.fetchone()
                    return dict(row) if row else None
        except Exception as e:
            logger.error(f"❌ Failed to get user: {e}")
            return None
    
    async def log_command(self, user_id: int, command: str, args: str, 
                         success: bool = True, error_message: str = None) -> bool:
        """تسجيل تنفيذ أمر"""
        try:
            async with self.get_connection() as db:
                await db.execute(
                    '''INSERT INTO command_logs 
                       (user_id, command, args, success, error_message) 
                       VALUES (?, ?, ?, ?, ?)''',
                    (user_id, command, args, success, error_message)
                )
                await db.commit()
            return True
        except Exception as e:
            logger.error(f"❌ Failed to log command: {e}")
            return False
    
    async def get_command_history(self, user_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        """الحصول على سجل الأوامر للمستخدم"""
        try:
            async with self.get_connection() as db:
                db.row_factory = aiosqlite.Row
                async with db.execute(
                    '''SELECT * FROM command_logs 
                       WHERE user_id = ? 
                       ORDER BY executed_at DESC 
                       LIMIT ?''',
                    (user_id, limit)
                ) as cursor:
                    rows = await cursor.fetchall()
                    return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"❌ Failed to get command history: {e}")
            return []
    
    async def add_event(self, event_type: str, description: str, 
                       user_id: int = None, data: str = None) -> bool:
        """تسجيل حدث عام"""
        try:
            async with self.get_connection() as db:
                await db.execute(
                    '''INSERT INTO events 
                       (event_type, description, user_id, data) 
                       VALUES (?, ?, ?, ?)''',
                    (event_type, description, user_id, data)
                )
                await db.commit()
            return True
        except Exception as e:
            logger.error(f"❌ Failed to add event: {e}")
            return False
    
    async def update_player_data(self, player_id: int, user_id: int, 
                                character_name: str = None, level: int = None, 
                                money: int = None) -> bool:
        """تحديث بيانات اللاعب (RDO)"""
        try:
            async with self.get_connection() as db:
                # أولاً، تأكد من وجود المستخدم
                await self.add_user(user_id, f"Player_{player_id}")
                
                # ثم أضف/حدّث بيانات اللاعب
                await db.execute(
                    '''INSERT INTO player_data 
                       (player_id, user_id, character_name, level, money) 
                       VALUES (?, ?, ?, ?, ?)
                       ON CONFLICT(player_id) DO UPDATE SET
                       character_name = COALESCE(?, character_name),
                       level = COALESCE(?, level),
                       money = COALESCE(?, money),
                       last_seen = CURRENT_TIMESTAMP''',
                    (player_id, user_id, character_name, level, money,
                     character_name, level, money)
                )
                await db.commit()
            logger.info(f"✅ Player data updated: {character_name or player_id}")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to update player data: {e}")
            return False
    
    async def get_player_data(self, player_id: int) -> Optional[Dict[str, Any]]:
        """الحصول على بيانات اللاعب"""
        try:
            async with self.get_connection() as db:
                db.row_factory = aiosqlite.Row
                async with db.execute(
                    'SELECT * FROM player_data WHERE player_id = ?',
                    (player_id,)
                ) as cursor:
                    row = await cursor.fetchone()
                    return dict(row) if row else None
        except Exception as e:
            logger.error(f"❌ Failed to get player data: {e}")
            return None
    
    async def execute_query(self, query: str, params: tuple = None):
        """
        تنفيذ query مخصص (للحالات المتقدمة)
        ⚠️ استخدم فقط للـ SELECT queries
        """
        try:
            async with self.get_connection() as db:
                db.row_factory = aiosqlite.Row
                async with db.execute(query, params or ()) as cursor:
                    rows = await cursor.fetchall()
                    return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"❌ Query execution failed: {e}")
            return []

db = DatabaseManager()