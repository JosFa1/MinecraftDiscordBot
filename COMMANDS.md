# Command Reference

Complete list of all bot commands organized by category.

---

## 🔐 Whitelist Commands

### `/whitelist <minecraft_name>`
Add yourself to the server whitelist.
- **Cooldown:** 24 hours between requests
- **Limit:** 3 Minecraft names per Discord account
- **Example:** `/whitelist Steve`

### `/whitelist-remove <minecraft_name>` 🔒 Staff Only
Remove a player from the whitelist.
- **Example:** `/whitelist-remove Griefer123`

### `/whitelist-list` 🔒 Staff Only
View all whitelisted players.

---

## 🎮 Server Commands

### `/status`
Check current server status, player count, and who's online.

### `/restart [seconds]` 🔒 Admin Only
Restart the server with a countdown.
- **Default:** 60 seconds
- **Requires confirmation:** Use `/restart-confirm` within 60 seconds
- **Example:** `/restart 120`

### `/restart-confirm` 🔒 Admin Only
Confirm a pending server restart.

### `/lock` 🔒 Admin Only
Lock the server to prevent all joins (even whitelisted players).

### `/unlock` 🔒 Admin Only
Unlock the server to allow whitelisted players to join.

### `/broadcast <message>` 🔒 Admin Only
Send a message to all online players.
- **Example:** `/broadcast Server maintenance in 10 minutes!`

---

## 🛡️ Moderation Commands

### `/kick <minecraft_name> [reason]` 🔒 Moderator
Kick a player from the server.
- **Example:** `/kick Steve Breaking server rules`

### `/ban <minecraft_name> [reason]` 🔒 Moderator
Ban a player from the server.
- **Example:** `/ban Griefer123 Griefing other players`

### `/warn <minecraft_name> <reason>` 🔒 Moderator
Warn a player (recorded in their profile).
- **Example:** `/warn Steve Please don't spam chat`

### `/staffnote <minecraft_name> <note>` 🔒 Staff Only
Add a staff note about a player (only visible to staff).
- **Example:** `/staffnote Steve Helped new players today`

---

## 📊 Player Info Commands

### `/player <minecraft_name>`
View detailed player information.
- Shows: Playtime, deaths, first joined, last seen
- **Staff see:** Warnings and staff notes
- **Security:** Never shows coordinates
- **Example:** `/player Steve`

---

## 🕰️ Time Capsule Commands

### `/timecapsule-create <message> <duration>`
Create a time capsule message for your future self.
- **Duration format:** `30d` (days), `2w` (weeks), `12h` (hours)
- **Limits:** 1 hour minimum, 1 year maximum, 5 active capsules per player
- **Example:** `/timecapsule-create "Did you finish the castle?" 30d`

### `/timecapsule-list`
View your active time capsules.

### `/timecapsule-cancel <capsule_id>`
Cancel a time capsule before it's delivered.
- **Example:** `/timecapsule-cancel 5`

---

## 🏗️ Build Showcase Commands

### `/build-link <build_name> <screenshot>`
Link a screenshot to your build.
- Creates a new build if it doesn't exist
- **Example:** Upload image and use `/build-link MyCastle`

### `/builds-list`
View all builds in the gallery.

### `/build-view <build_name>`
View details and screenshots of a specific build.
- **Example:** `/build-view MyCastle`

### `/build-description <build_name> <description>`
Set or update the description for your build.
- **Max length:** 500 characters
- **Example:** `/build-description MyCastle "A medieval castle with working drawbridge"`

---

## 🔔 Alert Commands

### `/alert-friend <minecraft_name>`
Get notified when a specific friend joins the server.
- **Limit:** 5 active alerts per player
- **Example:** `/alert-friend Steve`

### `/alert-players <count>`
Get notified when at least X players are online.
- **Range:** 1-20 players
- **Example:** `/alert-players 3`

### `/alert-list`
View all your active alerts.

### `/alert-remove <alert_id>`
Remove an alert.
- **Example:** `/alert-remove 3`

---

## 📬 Messaging Commands

### `/msg <minecraft_name> <message>`
Send a message to an offline player.
- They'll see it when they next log in
- **Max length:** 500 characters
- **Example:** `/msg Steve Great building! Check out the new farm when you're online.`

---

## 🎉 Event Commands

### `/event-create <title> <description> <date>`
Create a server event.
- **Date format:** `YYYY-MM-DD HH:MM`
- **Example:** `/event-create "Dragon Fight" "Let's defeat the Ender Dragon!" "2025-12-25 20:00"`

### `/event-list`
View all upcoming events.

---

## ✨ Custom Join Message Commands

### `/joinmessage-set <message>`
Set a custom message that shows when you join the server.
- **Max length:** 200 characters
- **Example:** `/joinmessage-set "Steve arrives with cookies for everyone!"`

### `/joinmessage-clear`
Remove your custom join message.

### `/joinmessage-view`
View your current custom join message.

---

## 🖥️ Console Channel

**Staff only** - Messages sent in the console channel are executed as Minecraft commands.

**How to use:**
1. Go to the designated console channel
2. Type any Minecraft command (without the leading `/`)
3. Bot executes it and returns the output

**Examples:**
```
list
tp Steve Alex
gamemode creative Steve
whitelist list
```

**Security:**
- Coordinates are automatically filtered from output
- Only staff can use console commands
- All commands are logged

---

## Permission Levels

### 👤 Everyone
- Whitelist commands (self-service)
- Status check
- Player info lookup
- Time capsules
- Build showcase
- Alerts
- Messaging
- Join messages

### 👮 Staff
- Console channel (read-only or safe commands)
- View warnings and staff notes

### 🛡️ Moderator
- Kick, ban, warn
- Add staff notes
- Console channel (more commands)

### 👑 Admin
- Server control (restart, lock/unlock)
- Whitelist management
- Broadcast messages
- Console channel (all commands)

---

## Tips

### Coordinate Safety
- Bot automatically filters coordinates from all outputs
- Player info commands never show locations
- Only shows world names ("Overworld", "Nether", "End")

### Rate Limiting
- Bot batches log messages to prevent spam
- Join/leave events are combined every 30 seconds
- High priority messages (bans, crashes) are sent immediately

### Notifications
- Time capsules are delivered via DM
- Alerts can ping you in a channel or send DMs
- Offline messages notify players when they join

### Background Features
- Story recaps are posted automatically weekly (Sundays)
- Time capsules are checked every 5 minutes
- Message queue runs continuously to batch logs

---

For more details, see `FEATURE_PLAN.md`.
