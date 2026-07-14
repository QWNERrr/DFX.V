import discord
from discord.ext import commands
import subprocess
import logging
from typing import List
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.security import validate_command, log_command_execution

logger = logging.getLogger(__name__)

class AdminCog(commands.Cog):
    """أوامر النظام والإدارة"""
    
    def __init__(self, bot):
        self.bot = bot
        self.config = bot.config
        self.owner_ids = self.config['bot']['owner_ids']
        self.db = bot.db
    
    def is_owner(self, user_id: int) -> bool:
        """التحقق من أن المستخدم هو مالك البوت"""
        return user_id in self.owner_ids
    
    @commands.command(name='exec')
    async def execute_command(self, ctx, command: str, *args):
        """تنفيذ أوامر النظام بأمان"""
        
        # فحص الأذونات
        if not self.is_owner(ctx.author.id):
            logger.warning(f"Unauthorized exec attempt by {ctx.author} ({ctx.author.id})")
            
            await self.db.log_command(
                ctx.author.id,
                command,
                ' '.join(args),
                success=False,
                error_message="Unauthorized attempt"
            )
            
            await ctx.send("❌ أنت غير مصرح بتنفيذ هذا الأمر")
            return
        
        await self.db.add_user(ctx.author.id, str(ctx.author))
        
        # التحقق من الأمر والمعاملات
        is_valid, error_msg = validate_command(command, list(args))
        if not is_valid:
            await ctx.send(error_msg)
            
            await self.db.log_command(
                ctx.author.id,
                command,
                ' '.join(args),
                success=False,
                error_message=error_msg
            )
            return
        
        # تنفيذ الأمر
        try:
            full_command = [command] + list(args)
            result = subprocess.run(
                full_command,
                capture_output=True,
                text=True,
                timeout=5,
                check=True
            )
            
            output = result.stdout[:1900] if result.stdout else "✅ تم بنجاح"
            await ctx.send(f"```\n{output}\n```")
            
            await self.db.log_command(
                ctx.author.id,
                command,
                ' '.join(args),
                success=True
            )
            
            logger.info(f"✅ Command executed: {command} by {ctx.author}")
            
        except subprocess.TimeoutExpired:
            error_msg = "انتهت مهلة انتظار الأمر"
            await ctx.send(f"❌ {error_msg}")
            
            await self.db.log_command(
                ctx.author.id,
                command,
                ' '.join(args),
                success=False,
                error_message=error_msg
            )
            
        except subprocess.CalledProcessError as e:
            error_msg = f"فشل الأمر برمز {e.returncode}"
            await ctx.send(f"❌ {error_msg}")
            
            await self.db.log_command(
                ctx.author.id,
                command,
                ' '.join(args),
                success=False,
                error_message=error_msg
            )
            
        except Exception as e:
            logger.error(f"Unexpected error in exec: {str(e)}")
            await ctx.send("❌ حدث خطأ غير متوقع")
            
            await self.db.log_command(
                ctx.author.id,
                command,
                ' '.join(args),
                success=False,
                error_message=f"Unexpected: {str(e)}"
            )
    
    @commands.command(name='ping')
    async def ping(self, ctx):
        """تحقق من أن البوت يعمل"""
        await ctx.send(f"🏓 Pong! `{round(self.bot.latency * 1000)}ms`")
    
    @commands.command(name='history')
    async def command_history(self, ctx):
        """عرض آخر 10 أوامر نفذتها"""
        
        if not self.is_owner(ctx.author.id):
            await ctx.send("❌ غير مصرح")
            return
        
        history = await self.db.get_command_history(ctx.author.id, limit=10)
        
        if not history:
            await ctx.send("لا توجد سجلات")
            return
        
        embed = discord.Embed(
            title="📋 سجل الأوامر",
            color=discord.Color.blue()
        )
        
        for log in history:
            status = "✅" if log['success'] else "❌"
            embed.add_field(
                name=f"{status} {log['command']}",
                value=f"```{log['args']}\n{log['executed_at']}```",
                inline=False
            )
        
        await ctx.send(embed=embed)

async def setup(bot):
    """تحميل Cog"""
    await bot.add_cog(AdminCog(bot))