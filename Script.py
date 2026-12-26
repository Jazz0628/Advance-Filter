# Use @Get_emojiIDbot to get the premium emoji ID.
# Example of adding a premium emoji to message: "hello <emoji id='5210956306952758910'>👋</emoji> dear"
# If the ID (5210956306952758910) does not work, the normal emoji (👋) will be used as the default.
# The bot owner must have Telegram Premium to use premium emojis in the bot.

class script(object):

    START_TXT = """👋 <b>Hello {}, <i>{}</i></b>

<blockquote>🎬 <b>Welcome to <a href="https://t.me/tamilmoviesdownloadtorrent">Tamil Movies Download</a></b> — your fast, smart Auto Filter &amp; Streaming Bot!

Add me to your group or search directly here for instant <b>Movies &amp; Web Series</b> with multi-audio filters, watchlists, and high-speed streaming links. 🚀</blockquote>"""

    MY_ABOUT_TXT = """🤖 <b>System Architecture &amp; Info</b>

<blockquote>🎬 <b>Channel</b>: <a href="https://t.me/tamilmoviesdownloadtorrent">Tamil Movies Download</a>
🗄️ <b>Database</b>: <a href="https://www.mongodb.com">MongoDB Atlas</a>
🐍 <b>Language</b>: <a href="https://www.python.org">Python 3.11+</a>
⚡ <b>Framework</b>: <a href="https://kurigram.icu/">Kurigram Async</a></blockquote>"""

    MY_OWNER_TXT = """👨‍💻 <b>Channel &amp; Support Details</b>

<blockquote>🎬 <b>Official Channel</b>: <a href="https://t.me/tamilmoviesdownloadtorrent">Tamil Movies Download</a>
💬 <b>Telegram</b>: @tamilmoviesdownloadtorrent
🛠️ <b>Support</b>: Available 24/7 via our Official Channel</blockquote>"""

    STATUS_TXT = """📊 <b>Tamil Movies Download — System Diagnostics</b>

<blockquote><b>👥 User &amp; Group Metrics</b>
• 👤 Total Users: <code>{}</code>
• 💎 Premium Users: <code>{}</code>
• 👥 Connected Chats: <code>{}</code>

<b>🗄️ Data Database</b>
• 📦 Storage Used: <code>{}</code>

<b>🗳️ Primary Files Database</b>
• 🗂️ Indexed Files: <code>{}</code>
• 📦 Storage Used: <code>{}</code>

<b>🗳️ Secondary Files Database</b>
• 🗂️ Indexed Files: <code>{}</code>
• 📦 Storage Used: <code>{}</code>

<b>🚀 System Uptime</b>: <code>{}</code></blockquote>"""

    NEW_GROUP_TXT = """📌 <b>#NewGroup Connected</b>

🏷️ <b>Title</b>: {}
🆔 <b>ID</b>: <code>{}</code>
🔗 <b>Username</b>: {}
👥 <b>Total Members</b>: <code>{}</code>"""

    NEW_USER_TXT = """👤 <b>#NewUser Started Bot</b>

🧑 <b>Name</b>: {}
🆔 <b>ID</b>: <code>{}</code>"""

    NOT_FILE_TXT = """👋 <b>Hello {},</b>

<blockquote>😔 <b>No files were found for:</b> <code>{}</code></blockquote>

<b>🔍 Why might this title be missing?</b>
• ✏️ <b>Spelling Error</b> — Double-check the exact title or release year.
• ⏳ <b>Not Released Yet</b> — Digital/OTT print may not be out yet.
• 🗂️ <b>Not Indexed Yet</b> — Our team may still be uploading this title.

<b>💡 Quick Search Tips:</b>
• 🎬 <b>Movies</b>: <code>Movie Name 2024</code> or <code>Movie Name Tamil</code>
• 📺 <b>Series</b>: <code>Series Name S01</code> or <code>Series Name S01E01</code>
• 📝 Type <code>/request Title Year</code> to notify our upload team!"""
    
    IMDB_TEMPLATE = """🎬 <b>{title}</b> ({year})

<blockquote>🏷️ <b>Title</b>: <a href="{url}">{title}</a>
🎭 <b>Genres</b>: {genres}
⭐ <b>Rating</b>: <code>{rating} / 10</code>
🌐 <b>Languages</b>: {languages}
⏱️ <b>Runtime</b>: <code>{runtime}</code></blockquote>

🗣️ <b>Requested by</b>: {mention}
⚡ <b>Powered by</b>: <a href="https://t.me/tamilmoviesdownloadtorrent"><b>Tamil Movies Download</b></a>"""

    FILE_CAPTION = """📁 <b><a href="https://t.me/tamilmoviesdownloadtorrent">{file_name}</a></b>

🔊 <b>Audio:</b> <code>{audio}</code>
⚜️ <b>Powered By:</b> <a href="https://t.me/tamilmoviesdownloadtorrent">Tamil Movies Download</a>

<blockquote>⚠️ <i>Click ✖️ Close below once you have saved or forwarded this file!</i></blockquote>"""

    WELCOME_TEXT = """👋 <b>Hello {mention},</b>

<blockquote>✨ Welcome to <b>{title}</b>! Type any movie or series name below to get instant download &amp; streaming links. 🎬</blockquote>"""

    HELP_TXT = """👋 <b>Hello {},</b>

<blockquote>✨ Welcome to <b><a href="https://t.me/tamilmoviesdownloadtorrent">Tamil Movies Download</a></b> — your instant Movie &amp; Series delivery bot!</blockquote>

<b>🌟 Key Features:</b>
• 🔍 <b>Smart Auto-Filter</b> — Search by title, year, or audio language (e.g. <code>Title Tamil</code>).
• ⚡ <b>Stream &amp; Fast Download</b> — Watch online or download directly at high speed.
• 🔖 <b>Watchlist &amp; Favorites</b> — Save titles with one tap for later.
• 🎯 <b>Precision Filters</b> — Filter by Audio Language, Quality, Season &amp; Episode.

<i>Explore all commands using the buttons below 👇</i>"""

    ADMIN_COMMAND_TXT = """🛡️ <b>Admin Commands Panel</b>

<blockquote><b>⚙️ System &amp; Database</b>
• 📊 /stats — Check system diagnostics
• 🔄 /restart — Reboot bot cleanly
• 🛠️ /repair_mode — Toggle maintenance mode
• 🗳️ /index — Index channel files
• 📑 /index_channels — List indexed channels
• 🗑️ /delete — Delete files by query
• 💥 /delete_all — Wipe indexed DB
• 🌌 /set_video_cover — Set video cover photo
• 🗑️ /del_video_cover — Remove video cover

<b>📢 Broadcast &amp; Groups</b>
• 📢 /broadcast — PM broadcast
• 📣 /grp_broadcast — Group broadcast
• 📌 /pin_broadcast — Pinned PM broadcast
• 📍 /pin_grp_broadcast — Pinned group broadcast
• 👥 /users — PM users stats
• 📁 /chats — Group chats stats
• 🚪 /leave — Leave group chat
• 🔗 /invite_link — Create invite link

<b>💎 VIP Premium &amp; FSub</b>
• 👑 /add_prm — Grant VIP status
• 🚫 /rm_prm — Revoke VIP status
• 🛡️ /set_fsub — Force-Sub channels
• 🔔 /set_req_fsub — Request FSub channel</blockquote>"""
    
    PLAN_TXT = """💎 <b>Upgrade to Tamil Movies Download VIP</b>

<blockquote>Unlock ad-free, instant direct file delivery and high-speed cloud streaming without limits!</blockquote>

<b>🔥 VIP Benefits:</b>
• 🚫 <b>100% Ad-Free</b> — No shortlink redirects or verification gates
• ⚡ <b>Instant Watch &amp; Download</b> — Direct cloud streaming &amp; fast links
• 🔓 <b>Bypass Force-Sub</b> — No channel join prompts
• 🔖 <b>Unlimited Watchlist &amp; Favorites</b>
• 💬 <b>Priority Request Fulfillment</b>

<b>🏷️ Available Plans:</b>
<blockquote>{}</blockquote>

💳 <b>Tap "Activate Plan" below to pay via UPI &amp; upload your slip, or contact:</b> @{}"""

    USER_COMMAND_TXT = """👤 <b>User Commands Panel</b>

<blockquote><b>🎬 Search &amp; Library</b>
• 🚀 /start — Check if bot is active
• 🔖 /watchlist — View your saved Watchlist
• ❤️ /favorites — View your saved Favorites
• 📝 /request — Request a movie or TV series
• 📥 /download — Download videos from YouTube, IG, FB &amp; TikTok

<b>⚙️ Group &amp; Settings</b>
• ⚙️ /settings — Customize group filter preferences
• 🔗 /connect — Manage group settings from PM
• 🆔 /id — Check current chat or user ID

<b>💎 VIP &amp; Utilities</b>
• 💎 /plan — View VIP subscription plans
• 👑 /myplan — Check your active VIP status
• 🖼️ /img_2_link — Upload an image &amp; get a direct URL</blockquote>"""
    
    SOURCE_TXT = """📂 <b>Tamil Movies Download</b>

<blockquote>🎬 <b>Official Channel</b>: <a href="https://t.me/tamilmoviesdownloadtorrent">Tamil Movies Download</a>
🛠️ <b>Maintained By</b>: @tamilmoviesdownloadtorrent</blockquote>"""


    NEW_ADDED_TEMPLATE = """✅ <b>New Content Added</b>

<blockquote>🏷️ <b>Title</b>: <a href="{url}">{title}</a>
🎭 <b>Genres</b>: {genres}
📆 <b>Year</b>: {year}
⭐ <b>Rating</b>: <code>{rating} / 10</code>
🌐 <b>Languages</b>: {languages}
⏱️ <b>Runtime</b>: <code>{runtime}</code></blockquote>"""