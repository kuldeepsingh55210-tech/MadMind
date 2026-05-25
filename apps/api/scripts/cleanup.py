import asyncio
import logging
from datetime import datetime, timedelta, timezone
from db.connection import AsyncSessionLocal
from sqlalchemy import text

logger = logging.getLogger(__name__)

async def run_cleanup():
    """Delete anonymous conversations older than 7 days"""
    async with AsyncSessionLocal() as session:
        try:
            cutoff = datetime.now(timezone.utc) - timedelta(days=7)
            
            # Delete messages from old anonymous conversations
            result1 = await session.execute(text("""
                DELETE FROM messages 
                WHERE conversation_id IN (
                    SELECT id FROM conversations 
                    WHERE user_id IS NULL 
                    AND created_at < :cutoff
                )
            """), {"cutoff": cutoff})
            
            # Delete citations from those messages
            result2 = await session.execute(text("""
                DELETE FROM citations
                WHERE message_id NOT IN (
                    SELECT id FROM messages
                )
            """))
            
            # Delete old anonymous conversations
            result3 = await session.execute(text("""
                DELETE FROM conversations
                WHERE user_id IS NULL
                AND created_at < :cutoff
            """), {"cutoff": cutoff})
            
            await session.commit()
            
            logger.info(
                f"Cleanup complete: "
                f"deleted {result3.rowcount} conversations, "
                f"{result1.rowcount} messages"
            )
            
        except Exception as e:
            await session.rollback()
            logger.error(f"Cleanup failed: {e}")

async def daily_cleanup_loop():
    """Run cleanup every 24 hours"""
    while True:
        await asyncio.sleep(86400)  # 24 hours
        logger.info("Running daily cleanup...")
        await run_cleanup()
