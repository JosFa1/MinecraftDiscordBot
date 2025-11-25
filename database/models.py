"""
Database models for the Minecraft Discord Bot
"""
from sqlalchemy import Column, Integer, String, BigInteger, DateTime, Boolean, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import pytz

Base = declarative_base()


class Player(Base):
    """Player information linking Discord accounts to Minecraft accounts"""
    __tablename__ = 'players'
    
    id = Column(Integer, primary_key=True)
    discord_id = Column(BigInteger, unique=True, nullable=False, index=True)
    minecraft_name = Column(String(16), nullable=False, index=True)
    first_joined = Column(DateTime, default=datetime.utcnow)
    last_seen = Column(DateTime, default=datetime.utcnow)
    total_playtime_seconds = Column(Integer, default=0)
    death_count = Column(Integer, default=0)
    custom_join_message = Column(String(200), nullable=True)
    is_banned = Column(Boolean, default=False)
    
    # Relationships
    whitelists = relationship('Whitelist', back_populates='player', cascade='all, delete-orphan')
    warnings = relationship('Warning', back_populates='player', cascade='all, delete-orphan')
    time_capsules = relationship('TimeCapsule', back_populates='player', cascade='all, delete-orphan')
    builds = relationship('Build', back_populates='owner', cascade='all, delete-orphan')
    alerts = relationship('Alert', back_populates='player', cascade='all, delete-orphan')
    received_messages = relationship('OfflineMessage', back_populates='recipient', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f"<Player(discord_id={self.discord_id}, minecraft_name={self.minecraft_name})>"


class Whitelist(Base):
    """Whitelist entries with cooldown tracking"""
    __tablename__ = 'whitelist'
    
    id = Column(Integer, primary_key=True)
    player_id = Column(Integer, ForeignKey('players.id'), nullable=False)
    minecraft_name = Column(String(16), unique=True, nullable=False, index=True)
    added_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    player = relationship('Player', back_populates='whitelists')
    
    def __repr__(self):
        return f"<Whitelist(minecraft_name={self.minecraft_name}, active={self.is_active})>"


class TimeCapsule(Base):
    """Time capsule messages for future delivery"""
    __tablename__ = 'time_capsules'
    
    id = Column(Integer, primary_key=True)
    player_id = Column(Integer, ForeignKey('players.id'), nullable=False)
    message = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    deliver_at = Column(DateTime, nullable=False, index=True)
    delivered = Column(Boolean, default=False)
    
    # Relationships
    player = relationship('Player', back_populates='time_capsules')
    
    def __repr__(self):
        return f"<TimeCapsule(id={self.id}, player_id={self.player_id}, delivered={self.delivered})>"


class Build(Base):
    """Build showcase entries"""
    __tablename__ = 'builds'
    
    id = Column(Integer, primary_key=True)
    owner_id = Column(Integer, ForeignKey('players.id'), nullable=False)
    name = Column(String(50), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    world_name = Column(String(50), nullable=True)
    x_coord = Column(Integer, nullable=True)  # Stored internally, never shown in Discord
    y_coord = Column(Integer, nullable=True)
    z_coord = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    vote_count = Column(Integer, default=0)
    
    # Relationships
    owner = relationship('Player', back_populates='builds')
    screenshots = relationship('BuildScreenshot', back_populates='build', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f"<Build(name={self.name}, owner_id={self.owner_id})>"


class BuildScreenshot(Base):
    """Screenshots attached to builds"""
    __tablename__ = 'build_screenshots'
    
    id = Column(Integer, primary_key=True)
    build_id = Column(Integer, ForeignKey('builds.id'), nullable=False)
    url = Column(String(500), nullable=False)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    build = relationship('Build', back_populates='screenshots')
    
    def __repr__(self):
        return f"<BuildScreenshot(id={self.id}, build_id={self.build_id})>"


class Alert(Base):
    """Player activity alerts"""
    __tablename__ = 'alerts'
    
    id = Column(Integer, primary_key=True)
    player_id = Column(Integer, ForeignKey('players.id'), nullable=False)
    alert_type = Column(String(20), nullable=False)  # 'friend', 'player_count', 'staff'
    target_player = Column(String(16), nullable=True)  # For 'friend' type
    target_count = Column(Integer, nullable=True)  # For 'player_count' type
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    player = relationship('Player', back_populates='alerts')
    
    def __repr__(self):
        return f"<Alert(id={self.id}, type={self.alert_type}, active={self.is_active})>"


class OfflineMessage(Base):
    """Messages sent to offline players"""
    __tablename__ = 'offline_messages'
    
    id = Column(Integer, primary_key=True)
    recipient_id = Column(Integer, ForeignKey('players.id'), nullable=False)
    sender_discord_id = Column(BigInteger, nullable=False)
    sender_name = Column(String(100), nullable=False)
    message = Column(Text, nullable=False)
    sent_at = Column(DateTime, default=datetime.utcnow)
    read = Column(Boolean, default=False)
    
    # Relationships
    recipient = relationship('Player', back_populates='received_messages')
    
    def __repr__(self):
        return f"<OfflineMessage(id={self.id}, recipient_id={self.recipient_id}, read={self.read})>"


class Warning(Base):
    """Player warnings for moderation"""
    __tablename__ = 'warnings'
    
    id = Column(Integer, primary_key=True)
    player_id = Column(Integer, ForeignKey('players.id'), nullable=False)
    moderator_discord_id = Column(BigInteger, nullable=False)
    moderator_name = Column(String(100), nullable=False)
    reason = Column(Text, nullable=False)
    issued_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    player = relationship('Player', back_populates='warnings')
    
    def __repr__(self):
        return f"<Warning(id={self.id}, player_id={self.player_id})>"


class StaffNote(Base):
    """Staff-only notes about players"""
    __tablename__ = 'staff_notes'
    
    id = Column(Integer, primary_key=True)
    minecraft_name = Column(String(16), nullable=False, index=True)
    staff_discord_id = Column(BigInteger, nullable=False)
    staff_name = Column(String(100), nullable=False)
    note = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<StaffNote(id={self.id}, minecraft_name={self.minecraft_name})>"


class Event(Base):
    """Server events"""
    __tablename__ = 'events'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    event_time = Column(DateTime, nullable=False, index=True)
    created_by_discord_id = Column(BigInteger, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    message_id = Column(BigInteger, nullable=True)  # Discord message ID for reactions
    
    # Relationships
    participants = relationship('EventParticipant', back_populates='event', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f"<Event(id={self.id}, title={self.title})>"


class EventParticipant(Base):
    """Participants in events"""
    __tablename__ = 'event_participants'
    
    id = Column(Integer, primary_key=True)
    event_id = Column(Integer, ForeignKey('events.id'), nullable=False)
    discord_id = Column(BigInteger, nullable=False)
    joined_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    event = relationship('Event', back_populates='participants')
    
    def __repr__(self):
        return f"<EventParticipant(event_id={self.event_id}, discord_id={self.discord_id})>"


class ModAction(Base):
    """Moderation actions log"""
    __tablename__ = 'mod_actions'
    
    id = Column(Integer, primary_key=True)
    action_type = Column(String(20), nullable=False)  # kick, ban, mute, warn
    target_minecraft_name = Column(String(16), nullable=False, index=True)
    moderator_discord_id = Column(BigInteger, nullable=False)
    moderator_name = Column(String(100), nullable=False)
    reason = Column(Text, nullable=False)
    duration_minutes = Column(Integer, nullable=True)  # For temp bans/mutes
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f"<ModAction(type={self.action_type}, target={self.target_minecraft_name})>"


class ServerStats(Base):
    """Server statistics snapshots"""
    __tablename__ = 'server_stats'
    
    id = Column(Integer, primary_key=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    player_count = Column(Integer, default=0)
    tps = Column(String(10), nullable=True)
    memory_used_mb = Column(Integer, nullable=True)
    total_deaths = Column(Integer, default=0)
    total_playtime_hours = Column(Integer, default=0)
    
    def __repr__(self):
        return f"<ServerStats(timestamp={self.timestamp}, players={self.player_count})>"


# Database initialization
def init_db():
    """Initialize the database"""
    from sqlalchemy import create_engine
    from config import Config
    
    engine = create_engine(Config.DATABASE_URL)
    Base.metadata.create_all(engine)
    print("Database initialized successfully!")


if __name__ == '__main__':
    init_db()
