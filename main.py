import discord
from discord.ext import commands
import random
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
import asyncio

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

scheduler = AsyncIOScheduler()

@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')
    if not scheduler.running:
        scheduler.start()
        print("Scheduler started")

@bot.command(name='ping')
async def ping(ctx):
    server_id = ctx.guild.id
    channel_id = ctx.channel.id
    print(f"Received ping command from {ctx.guild.name} (ID: {server_id})")
    await send_message(server_id, channel_id, "here's a daily question")

async def send_message(guild_id, channel_id, message=None, embed=None):
    guild = bot.get_guild(guild_id)
    if guild is None:
        print(f"Guild {guild_id} not found")
        return
    channel = guild.get_channel(channel_id)
    if channel is None:
        print(f"Channel {channel_id} not found in guild {guild_id}")
        return
    if embed:
        await channel.send(embed=embed)
    else:
        await channel.send(message)
    print(f"Message sent to {guild.name} - {channel.name}")

async def send_scheduled_message(guild_id, channel_id, message):
    await send_message(guild_id, channel_id, message)

@bot.command(name='schedule')
async def schedule(ctx, interval_minutes: int, *, message: str):
    job_id = f"{ctx.guild.id}_{ctx.channel.id}_{scheduler.get_jobs().__len__()}"
    scheduler.add_job(
        send_scheduled_message,
        IntervalTrigger(minutes=interval_minutes),
        args=[ctx.guild.id, ctx.channel.id, message],
        id=job_id,
        replace_existing=False
    )
    await ctx.send(f"✓ Scheduled message every {interval_minutes} minutes!\nJob ID: `{job_id}`")

@bot.command(name='schedules')
async def list_schedules(ctx):
    jobs = scheduler.get_jobs()
    if not jobs:
        await ctx.send("No scheduled messages active")
        return
    
    msg = "**Active Schedules:**\n"
    for job in jobs:
        msg += f"- `{job.id}`\n"
    await ctx.send(msg)

@bot.command(name='unschedule')
async def unschedule(ctx, job_id: str):
    try:
        scheduler.remove_job(job_id)
        await ctx.send(f"✓ Removed schedule: `{job_id}`")
    except:
        await ctx.send(f"Schedule not found: `{job_id}`")

@bot.command(name='test')
async def test(ctx):
    questions = [
        "What is your favorite programming language?",
        "How do you handle errors in your code?",
        "What's the most challenging project you've worked on?",
        "How do you stay updated with new technologies?",
        "What's your approach to writing clean code?"
    ]
    selected_questions = random.sample(questions, 3)
    
    embed = discord.Embed(
        title="Daily Questions",
        color=discord.Color.blue()
    )
    
    description = ""
    for i, q in enumerate(selected_questions, 1):
        description += f"{i}. {q}\n"
    
    embed.description = description
    await send_message(ctx.guild.id, ctx.channel.id, embed=embed)

bot.run('YOUR_BOT_TOKEN')
