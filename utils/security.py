import re
import logging
from typing import Tuple, List

logger = logging.getLogger(__name__)

ALLOWED_COMMANDS = {
    'status': [],
    'ping': [r'^[a-zA-Z0-9.-]{1,255}$'],
    'version': []
}

def validate_command(command: str, args: List[str]) -> Tuple[bool, str]:
    """
    التحقق من صحة الأمر والمعاملات
    
    Returns:
        (is_valid, error_message)
    """
    if command not in ALLOWED_COMMANDS:
        return False, f"❌ أمر غير معروف: {command}"
    
    patterns = ALLOWED_COMMANDS[command]
    
    if len(args) > len(patterns):
        return False, f"❌ عدد معاملات كبير جداً (متوقع: {len(patterns)}, حصلنا على: {len(args)})"
    
    for i, (arg, pattern) in enumerate(zip(args, patterns)):
        if not re.match(pattern, arg):
            return False, f"❌ معامل #{i+1} غير صحيح: '{arg}'"
    
    return True, None

def log_command_execution(user_id: int, username: str, command: str, args: List[str], success: bool, error: str = None):
    """تسجيل محاولة تنفيذ الأمر"""
    status = "✅ SUCCESS" if success else "❌ FAILED"
    log_message = f"{status} | User: {username} ({user_id}) | Command: {command} {' '.join(args)}"
    
    if error:
        log_message += f" | Error: {error}"
    
    logger.info(log_message)