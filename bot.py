from aiohttp import web
import os
import asyncio
import discord
from discord import app_commands, Interaction, SelectOption
from discord.ext import commands
from discord.ui import View, Select
import os

QUEUE_CHANNEL_ID = 1393280926590570623
QUEUE_ROLES = [1396015092629377085, 1393280926116478985]
STATUS_ROLE = 1393280926116478985

intents = discord.Intents.default()
intents.guilds = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

class StatusDropdown(Select):
    def __init__(self, message: discord.Message):
        self.message = message
        options = [
            SelectOption(label="꒰ noted", emoji="<:bow2_dns:1400646390333575198>", value="noted"),
            SelectOption(label="꒰ processing", emoji="<:bow2_dns:1400646390333575198>", value="processing"),
            SelectOption(label="꒰ completed", emoji="<:bow2_dns:1400646390333575198>", value="completed")
        ]
        super().__init__(placeholder="status...", options=options, min_values=1, max_values=1)

    async def callback(self, interaction: Interaction):
        if STATUS_ROLE not in [role.id for role in interaction.user.roles]:
            await interaction.response.send_message("You do not have permission to change the status.", ephemeral=True)
            return

        content = self.message.content
        lines = content.split("\n")
        for i, line in enumerate(lines):
            if "order status" in line:
                lines[i] = f"<:blnk:1395590322460823625> **꒰ <:eepyl_dns:1400652842783477842><:eepyr_dns:1400652809493286973> order status<:tinyhp_dns:1400649184046223360> {self.values[0]} ꒱** <a:hrtsw:1395583967243141131>"
                break
        new_content = "\n".join(lines)

        await self.message.edit(content=new_content, view=self.view)
        await interaction.response.defer()

class StatusView(View):
    def __init__(self, message: discord.Message):
        super().__init__(timeout=None)
        self.add_item(StatusDropdown(message))

@bot.tree.command(name="q", description="add to waitlist ♡")
@app_commands.checks.has_any_role(*QUEUE_ROLES)
@app_commands.describe(
    customer="♡",
    type="♡",
    priority="♡",
    quantity="♡"
)
async def q(interaction: Interaction, customer: str, type: str, priority: str, quantity: str):
    await interaction.response.defer(ephemeral=True)

    channel = interaction.client.get_channel(QUEUE_CHANNEL_ID)
    if not channel:
        await interaction.followup.send("Queue channel not found.", ephemeral=True)
        return

    embed_content = (
        "**︶︶ ୨<:bunibowl_dns:1400652524268159016><:bunibowr_dns:1400652506203426878>୧ ︶︶**\n\n"
        f"**໒ ꒰ bonfy waitlist !! ꒱ ১**\n"
        f"{'<:divp_dns:1400701209219694653>' * 8}\n\n"
        f"**꒰ <:bow1_dns:1400646342489014293> customer<:tinyhp_dns:1400649184046223360> {customer} ꒱** <a:hrtsw:1395583967243141131>\n\n"
        f"**꒰ <:bow2_dns:1400646390333575198> type<:tinyhw_dns:1400649145760481432> {type} ꒱** <a:hrtsw:1395583967243141131>\n\n"
        f"**꒰ <:bow1_dns:1400646342489014293> priority<:tinyhp_dns:1400649184046223360> {priority} ꒱** <a:hrtsw:1395583967243141131>\n\n"
        f"**꒰ <:bow2_dns:1400646390333575198> quantity<:tinyhw_dns:1400649145760481432> {quantity} ꒱** <a:hrtsw:1395583967243141131>\n\n"
        f"{'<:divp_dns:1400701209219694653>' * 8}\n"
        f"<:blnk:1395590322460823625> **꒰ <:eepyl_dns:1400652842783477842><:eepyr_dns:1400652809493286973> order status<:tinyhp_dns:1400649184046223360> ꒱** <a:hrtsw:1395583967243141131>"
    )

    msg = await channel.send(embed=None, content=embed_content)
    await msg.edit(view=StatusView(msg))
    await interaction.followup.send("order added to waitlist! ♡", ephemeral=False)

@q.error
async def q_error(interaction: Interaction, error):
    if isinstance(error, app_commands.errors.MissingAnyRole):
        await interaction.response.send_message("You don't have permission to use this command.", ephemeral=True)
    else:
        await interaction.response.send_message(f"Error: {str(error)}", ephemeral=True)

@bot.event
async def on_ready():
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} commands.")
    except Exception as e:
        print(f"Error syncing commands: {e}")
    print(f"Logged in as {bot.user}")

async def handle(request):
    return web.Response(text="Bot is running")

port = int(os.getenv("PORT", 8080))
app = web.Application()
app.add_routes([web.get('/', handle)])

async def main():
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, '0.0.0.0', port)
    await site.start()
    print(f"Web server running on port {port}")

    await bot.start(os.getenv("DISCORD_TOKEN"))

asyncio.run(main())