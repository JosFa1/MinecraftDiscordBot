# Project Structure

```
MinecraftDiscordBot/
│
├── main.py                          # Main bot entry point
├── config.py                        # Configuration management
├── setup.py                         # Setup script
├── requirements.txt                 # Python dependencies
│
├── .env                            # Configuration (not in git)
├── .env.example                    # Configuration template
├── .gitignore                      # Git ignore rules
│
├── bot_data.db                     # SQLite database (not in git)
├── bot.log                         # Bot logs (not in git)
│
├── README.md                       # Project overview
├── QUICKSTART.md                   # Quick setup guide
├── FEATURE_PLAN.md                 # Complete feature documentation
├── COMMANDS.md                     # Command reference
├── LICENSE                         # MIT License
│
├── database/                       # Database layer
│   ├── __init__.py
│   ├── models.py                   # SQLAlchemy models
│   └── session.py                  # Database session management
│
├── utils/                          # Utility modules
│   ├── __init__.py
│   ├── rcon.py                     # RCON connection manager
│   ├── message_queue.py            # Message batching system
│   ├── filters.py                  # Coordinate filtering
│   └── permissions.py              # Permission checks
│
├── cogs/                           # Bot command modules
│   ├── whitelist.py                # Whitelist management
│   ├── server.py                   # Server control
│   ├── moderation.py               # Moderation tools
│   ├── stats.py                    # Player statistics
│   ├── time_capsules.py            # Time capsule system
│   ├── builds.py                   # Build showcase
│   ├── alerts.py                   # Personal alerts
│   ├── messages.py                 # Offline messages
│   ├── events.py                   # Event management
│   ├── console.py                  # Console channel handler
│   └── join_messages.py            # Custom join messages
│
└── tasks/                          # Background tasks
    ├── __init__.py
    ├── capsule_delivery.py         # Time capsule delivery
    └── story_recaps.py             # Weekly story generation
```

## Component Overview

### Core Files

**main.py**
- Bot initialization and startup
- Loads all cogs
- Starts background tasks
- Handles global events

**config.py**
- Loads environment variables
- Validates configuration
- Provides Config class for entire project

**setup.py**
- Installation script
- Dependency management
- Database initialization

### Database Layer (`database/`)

**models.py**
- SQLAlchemy ORM models
- All database tables:
  - Player
  - Whitelist
  - TimeCapsule
  - Build, BuildScreenshot
  - Alert
  - OfflineMessage
  - Warning, StaffNote
  - Event, EventParticipant
  - ModAction
  - ServerStats

**session.py**
- Database session management
- Context managers for transactions
- Connection pooling

### Utilities (`utils/`)

**rcon.py**
- RCON connection to Minecraft server
- Command execution
- Player list and server info
- Whitelist/ban management

**message_queue.py**
- Message batching to prevent rate limits
- Priority queue system
- Automatic sending at intervals

**filters.py**
- Coordinate detection and removal
- Safe player info filtering
- World name conversion

**permissions.py**
- Role-based permission checks
- Admin/Moderator/Staff helpers
- Interaction permission validators

### Command Modules (`cogs/`)

Each cog is a self-contained feature module:

**whitelist.py** - Self-service whitelist with cooldowns
**server.py** - Server control (restart, lock, status)
**moderation.py** - Kick, ban, warn, staff notes
**stats.py** - Player information lookup
**time_capsules.py** - Messages to future self
**builds.py** - Build gallery system
**alerts.py** - Personal activity notifications
**messages.py** - Offline messaging
**events.py** - Event creation and management
**console.py** - Direct command execution
**join_messages.py** - Custom join message system

### Background Tasks (`tasks/`)

**capsule_delivery.py**
- Checks every 5 minutes
- Delivers time capsules when ready
- Sends DMs to players

**story_recaps.py**
- Runs weekly (Sundays)
- Generates narrative recaps
- Posts to stories channel

## Data Flow

### Command Execution Flow
```
1. User types command in Discord
2. Discord.py receives interaction
3. Cog handler processes command
4. Permission check (if needed)
5. Database query/update (if needed)
6. RCON command to Minecraft (if needed)
7. Response sent to user
8. Log message queued (if needed)
```

### Message Batching Flow
```
1. Event occurs (player join, death, etc.)
2. Message added to queue with priority
3. Queue batches similar messages
4. After 30 seconds or when full:
   - Combine messages
   - Send single Discord message
   - Clear batch
```

### RCON Communication Flow
```
1. Bot needs to execute Minecraft command
2. RCONManager.execute_command() called
3. Opens RCON connection
4. Sends command
5. Receives response
6. Filters coordinates from response
7. Returns safe result
8. Connection closed
```

## Configuration Flow

```
.env file
    ↓
config.py loads variables
    ↓
Config class provides settings
    ↓
All modules import Config
    ↓
Access settings via Config.VARIABLE_NAME
```

## Database Schema

```
Player (main player data)
  ├── Whitelist entries (1-to-many)
  ├── Warnings (1-to-many)
  ├── TimeCapsules (1-to-many)
  ├── Builds (1-to-many)
  │   └── BuildScreenshots (1-to-many)
  ├── Alerts (1-to-many)
  └── OfflineMessages received (1-to-many)

Event (server events)
  └── EventParticipants (1-to-many)

ModAction (moderation log)
StaffNote (staff notes)
ServerStats (snapshots)
```

## Key Design Decisions

### Why Cogs?
- Modular organization
- Easy to enable/disable features
- Clean separation of concerns
- Can reload without restarting bot

### Why Message Batching?
- Discord rate limits: 5 messages/5 seconds
- Busy server = many join/leave events
- Batching prevents rate limit errors
- Reduces spam in channels

### Why SQLite?
- Simple setup, no separate database server
- Perfect for single-bot deployment
- Easy to backup (just copy .db file)
- Can upgrade to PostgreSQL if needed

### Why RCON?
- Standard protocol for Minecraft servers
- No need for custom plugin on Minecraft side
- Works with vanilla or any server type
- Secure with password authentication

### Why Filter Coordinates?
- Security against griefers
- Players can't find bases via Discord
- Staff can still check in-game
- Builds stay safe

## Extension Points

### Adding New Commands
1. Create new method in appropriate cog
2. Decorate with `@app_commands.command()`
3. Add permission checks if needed
4. Bot auto-loads on startup

### Adding New Database Tables
1. Add model to `database/models.py`
2. Run: `python -c "from database.models import init_db; init_db()"`
3. SQLAlchemy creates tables automatically

### Adding New Background Tasks
1. Create async function in `tasks/`
2. Import in `tasks/__init__.py`
3. Start in `main.py` setup_hook()

### Adding New Features
1. Create new cog file in `cogs/`
2. Add to cog_files list in `main.py`
3. Create database models if needed
4. Update documentation

## Deployment Options

### Local Development
```bash
python main.py
```

### Background Service (Linux)
```bash
# Create systemd service
sudo nano /etc/systemd/system/mcbot.service

[Unit]
Description=Minecraft Discord Bot
After=network.target

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/MinecraftDiscordBot
ExecStart=/usr/bin/python3 main.py
Restart=always

[Install]
WantedBy=multi-user.target

# Enable and start
sudo systemctl enable mcbot
sudo systemctl start mcbot
```

### Docker (Future)
- Could containerize for easier deployment
- Include Dockerfile in future version

### Cloud Hosting
- Works on any VPS (DigitalOcean, Linode, AWS EC2)
- Requires Python 3.8+ and internet connection
- Keep .env file secure!

## Performance Considerations

### Database
- SQLite handles <1000 players easily
- Indexes on frequently queried fields
- Consider PostgreSQL for larger servers

### Memory
- Typical usage: 50-100 MB RAM
- Increases with cached data
- Background tasks are lightweight

### CPU
- Minimal CPU usage
- Spikes during command execution
- RCON calls are async (non-blocking)

### Network
- Bot <-> Discord: Constant connection
- Bot <-> Minecraft: On-demand RCON
- Message batching reduces bandwidth

## Maintenance

### Regular Tasks
- Monitor bot.log for errors
- Backup bot_data.db regularly
- Update dependencies periodically
- Review and clear old logs

### Troubleshooting
- Check bot.log first
- Verify .env configuration
- Test RCON connection manually
- Check Discord bot permissions

### Updates
- Pull latest code from git
- Review CHANGELOG
- Update dependencies: `pip install -r requirements.txt --upgrade`
- Restart bot

## Security Best Practices

1. **Never commit .env file**
   - Contains sensitive tokens
   - Use .env.example as template

2. **Secure RCON password**
   - Use strong, unique password
   - Don't share publicly

3. **Limit bot permissions**
   - Only grant needed Discord permissions
   - Review role access regularly

4. **Filter user input**
   - Commands validate input
   - Join messages filtered for links
   - SQL injection prevented by ORM

5. **Keep dependencies updated**
   - Security patches
   - Bug fixes
   - `pip list --outdated`

## License

MIT License - See LICENSE file for details.
