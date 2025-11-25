"""
Time capsule delivery task
"""
import asyncio
from datetime import datetime
from database import get_db_session, TimeCapsule, Player
from config import Config
import logging

logger = logging.getLogger(__name__)


async def check_and_deliver_capsules(bot):
    """Check for time capsules ready to be delivered"""
    with get_db_session() as session:
        # Get capsules ready for delivery
        capsules = session.query(TimeCapsule).filter(
            TimeCapsule.delivered == False,
            TimeCapsule.deliver_at <= datetime.utcnow()
        ).all()
        
        for capsule in capsules:
            try:
                # Get player
                player = session.query(Player).filter_by(id=capsule.player_id).first()
                
                if not player:
                    continue
                
                # Try to send DM
                try:
                    user = await bot.fetch_user(player.discord_id)
                    
                    created_timestamp = int(capsule.created_at.timestamp())
                    
                    await user.send(
                        f"🕰️ **Time Capsule Opened!**\n\n"
                        f"You wrote this message to yourself on <t:{created_timestamp}:F>:\n\n"
                        f"> {capsule.message}\n\n"
                        f"We hope it brings back good memories! ✨"
                    )
                    
                    logger.info(f"Delivered time capsule {capsule.id} to player {player.minecraft_name}")
                except discord.errors.Forbidden:
                    logger.warning(f"Cannot send DM to user {player.discord_id}")
                except Exception as e:
                    logger.error(f"Failed to send time capsule {capsule.id}: {e}")
                
                # Mark as delivered
                capsule.delivered = True
                
                # Optional: Post to events channel
                if Config.CHANNEL_EVENTS:
                    channel = bot.get_channel(Config.CHANNEL_EVENTS)
                    if channel:
                        await channel.send(
                            f"🕰️ **{player.minecraft_name}** opened a time capsule!"
                        )
                
            except Exception as e:
                logger.error(f"Error delivering time capsule {capsule.id}: {e}")


async def time_capsule_task(bot):
    """Background task to deliver time capsules"""
    await bot.wait_until_ready()
    
    while not bot.is_closed():
        try:
            if Config.ENABLE_TIME_CAPSULES:
                await check_and_deliver_capsules(bot)
        except Exception as e:
            logger.error(f"Error in time capsule task: {e}")
        
        # Check every 5 minutes
        await asyncio.sleep(300)
