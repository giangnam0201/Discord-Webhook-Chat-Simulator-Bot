# Discord Webhook Chat Simulator Bot 🤖

A fun Discord bot that creates webhooks mimicking your server members and simulates realistic conversations between them!

## Features ✨

- **Webhook Creation**: Automatically creates webhooks for all members in your server
- **Member Mimicking**: Each webhook uses the real member's name and avatar
- **Realistic Conversations**: Randomly sends messages from `messages.txt` with natural timing
- **Easy Controls**: Simple slash commands to start/stop the simulation
- **Customizable**: Adjust message delays and webhook limits in config

## Setup 🛠️

### 1. Install Dependencies

```bash
pip install discord.py python-dotenv
```

### 2. Configure Bot Token

Create a `.env` file in the `discord_bot` folder:

```env
DISCORD_TOKEN=your_bot_token_here
```

### 3. Enable Bot Intents

In the [Discord Developer Portal](https://discord.com/developers/applications):
1. Go to your bot application
2. Navigate to **Bot** section
3. Enable these **Privileged Gateway Intents**:
   - ✅ Server Members Intent
   - ✅ Message Content Intent

### 4. Configure Settings

Edit `config.py` to set your channel and server IDs:

```python
TEXT_CHANNEL_ID =   # Channel where webhooks will chat
SERVER_ID =         # Server to clone members from
```

### 5. Bot Permissions

Invite your bot with these permissions:
- ✅ Manage Webhooks
- ✅ Send Messages
- ✅ View Channels

**Permission Integer**: `536870912`

## Usage 📖

### Running the Bot

```bash
python webhook_bot.py
```

### Slash Commands

| Command | Description |
|---------|-------------|
| `/start_chat` | Start the webhook chat simulation |
| `/stop_chat` | Stop the simulation |
| `/chat_status` | View current simulation status and active webhooks |
| `/recreate_webhooks` | Recreate webhooks (useful if members changed) |

### How It Works

1. Run the bot and use `/start_chat`
2. The bot will:
   - Fetch all human members from your server
   - Create webhooks for up to 10 random members (Discord's limit)
   - Start sending messages randomly from `messages.txt`
3. Messages appear as if real members are chatting!
4. Use `/stop_chat` to stop the simulation

## Configuration ⚙️

Edit `config.py` to customize:

```python
# Webhook bot settings
MESSAGE_DELAY_MIN = 3  # Minimum seconds between messages
MESSAGE_DELAY_MAX = 8  # Maximum seconds between messages
MAX_WEBHOOKS = 10      # Max webhooks to create (Discord limit)
```

## Messages File 📝

The bot reads from `messages.txt` (177 casual messages included). You can:
- Edit existing messages
- Add new messages (one per line)
- Customize to match your server's vibe

## Example Output

```
Logged in as WebhookBot (ID: 123456789)
------
Loaded 177 messages from messages.txt
Target channel: general
Created webhook for: Alice
Created webhook for: Bob
Created webhook for: Charlie
...
Alice: hey everyone! how's it going?
Bob: just chilling here
Charlie: what's everyone up to today?
```

## Troubleshooting 🔧

### "Could not find the server!"
- Make sure `SERVER_ID` in `config.py` matches your server ID
- Ensure the bot is in that server

### "Bot doesn't have MANAGE_WEBHOOKS permission!"
- Re-invite the bot with proper permissions
- Check channel-specific permission overrides

### "No webhooks available!"
- Run `/recreate_webhooks` to create them
- Check if the bot has permissions in the target channel

## Files 📁

- `webhook_bot.py` - Main bot code
- `config.py` - Configuration settings
- `messages.txt` - Messages for simulation (177 included)
- `.env` - Bot token (create this yourself)

## Notes 📌

- Discord limits channels to **15 webhooks max**
- If you have more than 15 members, the bot randomly selects 15
- Webhooks are deleted and recreated when using `/recreate_webhooks`
- The bot only creates webhooks for human members (bots are excluded)

## Have Fun! 🎉

Watch your server come alive with simulated conversations! Perfect for testing, demonstrations, or just having fun.

---

**Made with ❤️ by giangnma0201**
