"""
Message batching queue to prevent Discord rate limiting
"""
import asyncio
from typing import Dict, List, Optional
from datetime import datetime
import discord
from config import Config
import logging

logger = logging.getLogger(__name__)


class MessageBatch:
    """A batch of messages for a specific channel"""
    
    def __init__(self, channel_id: int, priority: int = 1):
        self.channel_id = channel_id
        self.priority = priority  # 0=high, 1=medium, 2=low
        self.messages: List[str] = []
        self.created_at = datetime.utcnow()
    
    def add_message(self, message: str):
        """Add a message to the batch"""
        self.messages.append(message)
    
    def should_send(self, max_age_seconds: int = None) -> bool:
        """Check if the batch should be sent"""
        if not self.messages:
            return False
        
        # High priority sends immediately
        if self.priority == 0:
            return True
        
        # Check age
        if max_age_seconds:
            age = (datetime.utcnow() - self.created_at).total_seconds()
            if age >= max_age_seconds:
                return True
        
        # Check size
        if len(self.messages) >= Config.MAX_MESSAGES_PER_BATCH:
            return True
        
        return False
    
    def get_combined_message(self) -> str:
        """Combine all messages into one"""
        if len(self.messages) == 1:
            return self.messages[0]
        
        # Combine multiple messages with bullet points
        return "\n".join(f"• {msg}" for msg in self.messages)


class MessageQueue:
    """Queue system for batching Discord messages"""
    
    def __init__(self, bot):
        self.bot = bot
        self.batches: Dict[int, MessageBatch] = {}
        self.rate_limit_delay = 1.0  # Delay between messages
        self.batch_interval = Config.MESSAGE_BATCH_INTERVAL
        self._task: Optional[asyncio.Task] = None
    
    def start(self):
        """Start the message processing loop"""
        if self._task is None or self._task.done():
            self._task = asyncio.create_task(self._process_loop())
            logger.info("Message queue started")
    
    def stop(self):
        """Stop the message processing loop"""
        if self._task and not self._task.done():
            self._task.cancel()
            logger.info("Message queue stopped")
    
    async def add_message(self, channel_id: int, message: str, priority: int = 1):
        """
        Add a message to the queue
        
        Args:
            channel_id: Discord channel ID
            message: Message content
            priority: 0=high (immediate), 1=medium (batch), 2=low (batch longer)
        """
        if channel_id not in self.batches:
            self.batches[channel_id] = MessageBatch(channel_id, priority)
        
        self.batches[channel_id].add_message(message)
        
        # High priority messages trigger immediate send
        if priority == 0:
            await self._send_batch(channel_id)
    
    async def _process_loop(self):
        """Background loop to process batched messages"""
        while True:
            try:
                await asyncio.sleep(self.batch_interval)
                
                # Check all batches
                for channel_id in list(self.batches.keys()):
                    batch = self.batches[channel_id]
                    
                    if batch.should_send(self.batch_interval):
                        await self._send_batch(channel_id)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in message queue loop: {e}")
    
    async def _send_batch(self, channel_id: int):
        """Send a batch of messages"""
        if channel_id not in self.batches:
            return
        
        batch = self.batches[channel_id]
        if not batch.messages:
            return
        
        try:
            channel = self.bot.get_channel(channel_id)
            if not channel:
                logger.warning(f"Channel {channel_id} not found")
                del self.batches[channel_id]
                return
            
            # Combine messages
            combined = batch.get_combined_message()
            
            # Send
            await channel.send(combined)
            
            # Remove batch
            del self.batches[channel_id]
            
            # Rate limit delay
            await asyncio.sleep(self.rate_limit_delay)
            
        except discord.errors.HTTPException as e:
            if e.status == 429:  # Rate limited
                logger.warning(f"Rate limited on channel {channel_id}, waiting...")
                await asyncio.sleep(5)
            else:
                logger.error(f"Failed to send batch to {channel_id}: {e}")
                del self.batches[channel_id]
        except Exception as e:
            logger.error(f"Error sending batch: {e}")
            del self.batches[channel_id]
    
    async def flush_all(self):
        """Send all pending batches immediately"""
        for channel_id in list(self.batches.keys()):
            await self._send_batch(channel_id)


class MessageHelper:
    """Helper for sending messages through the queue"""
    
    def __init__(self, queue: MessageQueue):
        self.queue = queue
    
    async def log_join(self, channel_id: int, player_name: str):
        """Log a player join"""
        await self.queue.add_message(channel_id, f"{player_name} joined", priority=1)
    
    async def log_leave(self, channel_id: int, player_name: str):
        """Log a player leave"""
        await self.queue.add_message(channel_id, f"{player_name} left", priority=1)
    
    async def log_death(self, channel_id: int, death_message: str):
        """Log a player death"""
        await self.queue.add_message(channel_id, death_message, priority=1)
    
    async def log_mod_action(self, channel_id: int, message: str):
        """Log a moderation action (high priority)"""
        await self.queue.add_message(channel_id, message, priority=0)
    
    async def log_technical(self, channel_id: int, message: str):
        """Log a technical event (high priority)"""
        await self.queue.add_message(channel_id, message, priority=0)
