"""
Discord Webhook Chat Simulator Bot
Creates webhooks mimicking server members and simulates conversations
"""

import discord
from discord import app_commands
from discord.ext import tasks
import asyncio
import os
import random
from dotenv import load_dotenv
import config

# Load environment variables
load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')

# Bot setup with necessary intents
intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.members = True  # Required to fetch all members

class WebhookChatBot(discord.Client):
    def __init__(self):
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)
        self.webhooks = {}  # Store webhooks: {member_id: webhook}
        self.messages = []
        self.is_chatting = False
        self.target_channel = None
        
    async def setup_hook(self):
        """Called when the bot is starting up"""
        await self.tree.sync()
        print("Command tree synced!")

client = WebhookChatBot()

def load_messages():
    """Load messages from messages.txt file"""
    try:
        with open(config.MESSAGES_FILE, 'r', encoding='utf-8') as f:
            messages = [line.strip() for line in f if line.strip()]
        return messages if messages else ["Hello!", "How are you?", "What's up?"]
    except FileNotFoundError:
        print(f"Warning: {config.MESSAGES_FILE} not found.")
        return ["Hello!", "How are you?", "What's up?"]

@client.event
async def on_ready():
    """Called when bot is ready"""
    print(f'Logged in as {client.user} (ID: {client.user.id})')
    print('------')
    
    # Load messages
    client.messages = load_messages()
    print(f"Loaded {len(client.messages)} messages from {config.MESSAGES_FILE}")
    
    # Get target channel
    client.target_channel = client.get_channel(config.TEXT_CHANNEL_ID)
    if client.target_channel:
        print(f"Target channel: {client.target_channel.name}")
    else:
        print(f"Warning: Could not find channel {config.TEXT_CHANNEL_ID}")

async def create_webhooks_for_members():
    """Create webhooks for server members"""
    try:
        # Get the server
        guild = client.get_guild(config.SERVER_ID)
        if not guild:
            return False, "Could not find the server!"
        
        # Get the target channel
        channel = client.target_channel
        if not channel:
            return False, "Could not find the target channel!"
        
        # Check permissions
        permissions = channel.permissions_for(guild.me)
        if not permissions.manage_webhooks:
            return False, "Bot doesn't have MANAGE_WEBHOOKS permission!"
        
        # Clear existing webhooks created by this bot
        existing_webhooks = await channel.webhooks()
        for webhook in existing_webhooks:
            if webhook.user == client.user:
                await webhook.delete()
                print(f"Deleted old webhook: {webhook.name}")
        
        # Get all members (excluding bots)
        members = [m for m in guild.members if not m.bot]
        print(f"Found {len(members)} human members in the server")
        
        # Limit to MAX_WEBHOOKS
        if len(members) > config.MAX_WEBHOOKS:
            members = random.sample(members, config.MAX_WEBHOOKS)
            print(f"Selected {config.MAX_WEBHOOKS} random members for webhooks")
        
        # Create webhooks for each member
        client.webhooks = {}
        for member in members:
            try:
                # Get member's avatar URL
                avatar_url = member.display_avatar.url
                
                # Create webhook
                webhook = await channel.create_webhook(
                    name=member.display_name,
                    avatar=await member.display_avatar.read()
                )
                
                client.webhooks[member.id] = {
                    'webhook': webhook,
                    'name': member.display_name,
                    'member': member
                }
                
                print(f"Created webhook for: {member.display_name}")
                
            except Exception as e:
                print(f"Error creating webhook for {member.display_name}: {e}")
        
        return True, f"Created {len(client.webhooks)} webhooks!"
        
    except Exception as e:
        return False, f"Error: {e}"

@tasks.loop()
async def chat_simulation():
    """Simulate chat by sending messages through random webhooks"""
    try:
        if not client.webhooks:
            print("No webhooks available!")
            chat_simulation.stop()
            client.is_chatting = False
            return
        
        # Pick a random webhook
        member_id = random.choice(list(client.webhooks.keys()))
        webhook_data = client.webhooks[member_id]
        webhook = webhook_data['webhook']
        
        # Pick a random message
        message = random.choice(client.messages)
        
        # Send the message
        await webhook.send(
            content=message,
            username=webhook_data['name'],
            avatar_url=webhook_data['member'].display_avatar.url
        )
        
        print(f"{webhook_data['name']}: {message[:50]}...")
        
        # Wait random time before next message
        await asyncio.sleep(random.uniform(config.MESSAGE_DELAY_MIN, config.MESSAGE_DELAY_MAX))
        
    except Exception as e:
        print(f"Error in chat simulation: {e}")

# Slash Commands

@client.tree.command(name="start_chat", description="Start the webhook chat simulation")
async def start_chat(interaction: discord.Interaction):
    """Start the chat simulation"""
    await interaction.response.defer(ephemeral=True)
    
    if client.is_chatting:
        await interaction.followup.send("❌ Chat simulation is already running!", ephemeral=True)
        return
    
    # Create webhooks if not already created
    if not client.webhooks:
        success, message = await create_webhooks_for_members()
        if not success:
            await interaction.followup.send(f"❌ {message}", ephemeral=True)
            return
    
    # Start the chat simulation
    client.is_chatting = True
    chat_simulation.start()
    
    embed = discord.Embed(
        title="✅ Chat Simulation Started!",
        description=f"**{len(client.webhooks)} members** are now chatting in {client.target_channel.mention}",
        color=discord.Color.green()
    )
    embed.add_field(name="Messages Loaded", value=str(len(client.messages)), inline=True)
    embed.add_field(name="Delay Range", value=f"{config.MESSAGE_DELAY_MIN}-{config.MESSAGE_DELAY_MAX}s", inline=True)
    
    await interaction.followup.send(embed=embed, ephemeral=True)

@client.tree.command(name="stop_chat", description="Stop the webhook chat simulation")
async def stop_chat(interaction: discord.Interaction):
    """Stop the chat simulation"""
    if not client.is_chatting:
        await interaction.response.send_message("❌ Chat simulation is not running!", ephemeral=True)
        return
    
    client.is_chatting = False
    chat_simulation.stop()
    
    embed = discord.Embed(
        title="🛑 Chat Simulation Stopped",
        description="The webhook chat has been stopped.",
        color=discord.Color.red()
    )
    
    await interaction.response.send_message(embed=embed, ephemeral=True)

@client.tree.command(name="chat_status", description="Show chat simulation status")
async def chat_status(interaction: discord.Interaction):
    """Display chat simulation status"""
    status = "🟢 Running" if client.is_chatting else "🔴 Stopped"
    
    embed = discord.Embed(
        title="📊 Chat Simulation Status",
        color=discord.Color.blue() if client.is_chatting else discord.Color.greyple()
    )
    embed.add_field(name="Status", value=status, inline=False)
    embed.add_field(name="Active Webhooks", value=str(len(client.webhooks)), inline=True)
    embed.add_field(name="Messages Loaded", value=str(len(client.messages)), inline=True)
    embed.add_field(name="Target Channel", value=client.target_channel.mention if client.target_channel else "Not set", inline=False)
    embed.add_field(name="Delay Range", value=f"{config.MESSAGE_DELAY_MIN}-{config.MESSAGE_DELAY_MAX}s", inline=True)
    
    if client.webhooks:
        member_names = [data['name'] for data in client.webhooks.values()]
        embed.add_field(
            name="Simulated Members",
            value=", ".join(member_names[:15]) + ("..." if len(member_names) >15 else ""),
            inline=False
        )
    
    await interaction.response.send_message(embed=embed)

@client.tree.command(name="recreate_webhooks", description="Recreate all webhooks (useful if members changed)")
async def recreate_webhooks(interaction: discord.Interaction):
    """Recreate webhooks for server members"""
    await interaction.response.defer(ephemeral=True)
    
    # Stop chat if running
    was_chatting = client.is_chatting
    if client.is_chatting:
        client.is_chatting = False
        chat_simulation.stop()
    
    # Recreate webhooks
    success, message = await create_webhooks_for_members()
    
    if success:
        embed = discord.Embed(
            title="✅ Webhooks Recreated!",
            description=message,
            color=discord.Color.green()
        )
        
        # Restart chat if it was running
        if was_chatting:
            client.is_chatting = True
            chat_simulation.start()
            embed.add_field(name="Status", value="Chat simulation restarted", inline=False)
    else:
        embed = discord.Embed(
            title="❌ Error",
            description=message,
            color=discord.Color.red()
        )
    
    await interaction.followup.send(embed=embed, ephemeral=True)

# Error handling
@client.event
async def on_error(event, *args, **kwargs):
    """Handle errors"""
    print(f"Error in {event}:")
    import traceback
    traceback.print_exc()

# Run the bot
if __name__ == "__main__":
    if TOKEN is None:
        print("Error: DISCORD_TOKEN not found in .env file")
        print("Please create a .env file with your bot token:")
        print("DISCORD_TOKEN=your_token_here")
    else:
        print("Starting Webhook Chat Simulator Bot...")
        client.run(TOKEN)
