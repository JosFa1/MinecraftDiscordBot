"""
Event management system
"""
import discord
from discord import app_commands
from discord.ext import commands
from datetime import datetime
from database import get_db_session, Event, EventParticipant
from config import Config
import logging

logger = logging.getLogger(__name__)


class EventsCog(commands.Cog):
    """Event management"""
    
    def __init__(self, bot):
        self.bot = bot
    
    @app_commands.command(name="event-create", description="Create a server event")
    @app_commands.describe(
        title="Event title",
        description="Event description",
        date="Date and time (YYYY-MM-DD HH:MM)"
    )
    async def create_event(
        self,
        interaction: discord.Interaction,
        title: str,
        description: str,
        date: str
    ):
        """Create an event"""
        try:
            event_time = datetime.strptime(date, "%Y-%m-%d %H:%M")
        except ValueError:
            await interaction.response.send_message(
                "❌ Invalid date format. Use: YYYY-MM-DD HH:MM (e.g., 2025-12-25 20:00)",
                ephemeral=True
            )
            return
        
        if event_time < datetime.utcnow():
            await interaction.response.send_message(
                "❌ Event time must be in the future.",
                ephemeral=True
            )
            return
        
        with get_db_session() as session:
            event = Event(
                title=title,
                description=description,
                event_time=event_time,
                created_by_discord_id=interaction.user.id
            )
            session.add(event)
            session.flush()
            
            event_id = event.id
        
        # Create event post
        timestamp = int(event_time.timestamp())
        
        embed = discord.Embed(
            title=f"🎉 {title}",
            description=description,
            color=discord.Color.green()
        )
        embed.add_field(name="When", value=f"<t:{timestamp}:F>", inline=False)
        embed.add_field(name="Countdown", value=f"<t:{timestamp}:R>", inline=False)
        embed.set_footer(text=f"Created by {interaction.user.name} • React with ✅ to join!")
        
        if Config.CHANNEL_EVENTS:
            channel = self.bot.get_channel(Config.CHANNEL_EVENTS)
            if channel:
                message = await channel.send(embed=embed)
                await message.add_reaction("✅")
                await message.add_reaction("❌")
                
                # Store message ID
                with get_db_session() as session:
                    event = session.query(Event).filter_by(id=event_id).first()
                    if event:
                        event.message_id = message.id
        
        await interaction.response.send_message(
            f"✅ Event **{title}** created!",
            ephemeral=True
        )
    
    @app_commands.command(name="event-list", description="View upcoming events")
    async def list_events(self, interaction: discord.Interaction):
        """List upcoming events"""
        await interaction.response.defer()
        
        with get_db_session() as session:
            events = session.query(Event).filter(
                Event.event_time > datetime.utcnow()
            ).order_by(Event.event_time).all()
            
            if not events:
                await interaction.followup.send("No upcoming events.")
                return
            
            embed = discord.Embed(
                title="📅 Upcoming Events",
                color=discord.Color.blue()
            )
            
            for event in events:
                timestamp = int(event.event_time.timestamp())
                participant_count = len(event.participants)
                
                value = f"{event.description}\n"
                value += f"**When:** <t:{timestamp}:R>\n"
                value += f"**Participants:** {participant_count}"
                
                embed.add_field(
                    name=event.title,
                    value=value,
                    inline=False
                )
            
            await interaction.followup.send(embed=embed)


async def setup(bot):
    await bot.add_cog(EventsCog(bot))
