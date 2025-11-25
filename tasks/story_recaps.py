"""
Story recap generation task
"""
import asyncio
from datetime import datetime, timedelta
from database import get_db_session, Player, ModAction, ServerStats
from config import Config
import logging

logger = logging.getLogger(__name__)


def generate_story_recap(stats: dict) -> str:
    """Generate a narrative story from stats"""
    story_parts = []
    
    # Header
    story_parts.append("📖 **This Week on the Server**\n")
    
    # New players
    if stats.get('new_players'):
        names = ", ".join(f"**{p}**" for p in stats['new_players'][:5])
        if len(stats['new_players']) == 1:
            story_parts.append(f"We welcomed a new adventurer: {names}! 👋")
        else:
            story_parts.append(f"We welcomed {len(stats['new_players'])} new adventurers: {names}! 👋")
    
    # Most active player
    if stats.get('most_active'):
        name, hours = stats['most_active']
        story_parts.append(
            f"\n**{name}** was our most dedicated player this week, "
            f"spending {hours} hours building, mining, and exploring! 🏆"
        )
    
    # Deaths
    if stats.get('most_deaths'):
        name, count = stats['most_deaths']
        if count > 5:
            story_parts.append(
                f"\n**{name}** had a rough week with {count} deaths. "
                f"Better luck next time! 💀"
            )
    
    # Total stats
    if stats.get('total_playtime'):
        story_parts.append(
            f"\nTogether, players spent **{stats['total_playtime']} hours** on the server this week!"
        )
    
    if stats.get('total_deaths'):
        story_parts.append(f"There were **{stats['total_deaths']} deaths** total.")
    
    # Footer
    story_parts.append("\n_Keep up the great work, everyone!_ ✨")
    
    return "\n".join(story_parts)


async def create_weekly_recap(bot):
    """Create a weekly story recap"""
    with get_db_session() as session:
        # Get stats from the past week
        week_ago = datetime.utcnow() - timedelta(days=7)
        
        # New players this week
        new_players = session.query(Player).filter(
            Player.first_joined >= week_ago
        ).all()
        
        # Most active player
        active_players = session.query(Player).filter(
            Player.last_seen >= week_ago
        ).order_by(Player.total_playtime_seconds.desc()).limit(1).all()
        
        # Player with most deaths
        death_leaders = session.query(Player).filter(
            Player.last_seen >= week_ago
        ).order_by(Player.death_count.desc()).limit(1).all()
        
        # Calculate total playtime this week
        all_active = session.query(Player).filter(
            Player.last_seen >= week_ago
        ).all()
        
        total_seconds = sum(p.total_playtime_seconds for p in all_active)
        total_hours = total_seconds // 3600
        
        total_deaths = sum(p.death_count for p in all_active)
        
        # Compile stats
        stats = {
            'new_players': [p.minecraft_name for p in new_players],
            'most_active': (active_players[0].minecraft_name, active_players[0].total_playtime_seconds // 3600) if active_players else None,
            'most_deaths': (death_leaders[0].minecraft_name, death_leaders[0].death_count) if death_leaders else None,
            'total_playtime': total_hours,
            'total_deaths': total_deaths
        }
        
        # Generate story
        story = generate_story_recap(stats)
        
        # Post to stories channel
        if Config.CHANNEL_STORIES:
            channel = bot.get_channel(Config.CHANNEL_STORIES)
            if channel:
                await channel.send(story)
                logger.info("Posted weekly story recap")


async def story_recap_task(bot):
    """Background task for story recaps"""
    await bot.wait_until_ready()
    
    # Wait for next Sunday at midnight
    while not bot.is_closed():
        try:
            if Config.ENABLE_STORY_RECAPS:
                now = datetime.utcnow()
                # Check if it's Sunday
                if now.weekday() == 6 and now.hour == 0:
                    await create_weekly_recap(bot)
                    # Wait 1 hour to avoid double posting
                    await asyncio.sleep(3600)
        except Exception as e:
            logger.error(f"Error in story recap task: {e}")
        
        # Check every hour
        await asyncio.sleep(3600)
