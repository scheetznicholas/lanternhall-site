"""Builds the static pages for lanternhallvr.com (GitHub Pages). Run: python3 build.py"""

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Cinzel+Decorative:wght@700&'
         'family=Source+Sans+3:wght@400;600;700&display=swap" rel="stylesheet">')
YT = "https://www.youtube.com/@LanternhallGames"
TRAILER = "https://www.youtube.com/watch?v=gIshD-eHbyM"   # opens in the frame below; YouTube is only asked once somebody presses play (privacy.html)
TWITCH = "https://www.twitch.tv/lanternhall"
X_URL = "https://x.com/lanternhallvr"
INSTAGRAM = "https://www.instagram.com/lanternhallvr/"
TIKTOK = "https://www.tiktok.com/@lanternhallvr"   # Nick 2026-12-05
FACEBOOK = "https://www.facebook.com/profile.php?id=61597077910480"
DISCORD = "https://discord.gg/UpqXYN8GYB"   # permanent invite (Nick 2026-11-28)
SHOP = "https://lanternhall-shop.fourthwall.com"   # Fourthwall merch store, live 2026-12-05 (Nick: "go live on site")
GAMES = "https://play.lanternhall.games"   # page with all games, live 2027-01-01 (Nick: "as a link next to the shop button")
MAIL = "support@lanternhallvr.com"
# The legal pages' source note (an HTML comment, never shown). Drop it once an attorney has reviewed them.
DRAFT_NOTE = "Draft reviewed by Claude, pending attorney review."
# The Roblox place's public link. None until the place is public: the home page's Roblox card then shows only its badge.
# Set it to the place URL and the card gains a "Play on Roblox" button.
ROBLOX_URL = "https://www.roblox.com/games/106954155577501/Lanternhall"
DEMO_URL = "https://play.lanternhallvr.com/"   # the browser demo, live 2026-12-30 (Nick: "put a link on the main website to try the demo")
QUEST_BETA_URL = "https://www.meta.com/s/kMQs0cgFV"
ROBLOX_CTA = (f'<div class="cta"><a class="btn" href="{ROBLOX_URL}">Play on Roblox</a></div>' if ROBLOX_URL else "")

import glob, html, json, os, re


def load_releases():
    """releases/<version>.md: a front-matter block (version, date, channel, title, announce) then '- ' bullets."""
    out = []
    for path in glob.glob("releases/*.md"):
        meta, bullets = {}, []
        text = open(path, encoding="utf-8").read().replace("\r\n", "\n")
        m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
        if m:
            for line in m.group(1).splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip()
            body = m.group(2)
        else:
            body = text
        for line in body.splitlines():
            if line.startswith("- "):
                bullets.append(line[2:].replace("**", "").strip())
        meta.setdefault("version", os.path.basename(path)[:-3])
        meta["bullets"] = bullets
        out.append(meta)
    out.sort(key=lambda r: [int(x) for x in re.findall(r"\d+", r["version"])], reverse=True)
    return out


RELEASES = load_releases()
LATEST = RELEASES[0] if RELEASES else None


def load_roblox():
    """roblox/releases.json (made by roblox_import.py from the Roblox repo's release log + roblox/notes.json), newest first.
    It never feeds notice.json or the Discord Action: both read releases/*.md only."""
    if not os.path.exists("roblox/releases.json"): return []
    doc = json.load(open("roblox/releases.json", encoding="utf-8"))
    if doc.get("schema") != 1: raise SystemExit("roblox/releases.json: unknown schema")
    return doc.get("releases") or []


ROBLOX_RELEASES = load_roblox()


def head(title, desc, page, og_image="assets/hero.jpg", bar="", note=""):
    """`bar`: extra markup inside the sticky header, under the links (the guide's book bar).
    `note`: an HTML comment put just under the doctype (never shown)."""
    nav = [("index.html", "Home"), ("guide.html", "Guide"), ("updates.html", "Updates"), ("support.html", "Support"), ("privacy.html", "Privacy"), (SHOP, "Shop"), (GAMES, "Our games")]
    links = "".join(f'<a href="{h}"{" aria-current=\"page\"" if h == page else ""}>{t}</a>' for h, t in nav)
    return f"""<!DOCTYPE html>
{f"<!-- {note} -->" + chr(10) if note else ""}<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://lanternhallvr.com/{og_image}">
<meta name="theme-color" content="#17110c">
<link rel="icon" href="assets/favicon.png">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
{FONTS}
<link rel="stylesheet" href="style.css">
</head><body>
<header class="nav"><div class="nav-in">
<a class="brand" href="index.html"><img src="assets/favicon.png" alt="">Lanternhall&trade;</a>
<nav class="nav-links">{links}</nav>
</div>{bar}</header>
"""


TRAILER_ID = TRAILER.split("v=")[1]
# the trailer in a carved frame. Without JavaScript, or with ctrl/middle click, the links still go to YouTube.
_CORNER = '<path d="M4 60V22Q4 4 22 4H60M12 52V26Q12 12 26 12H52"/><path class="f" d="M24 24c9 0 15 5 17 13-8-1-13-6-17-13zm0 0c0 9 5 15 13 17-1-8-6-13-13-17z"/><circle class="f" cx="22" cy="22" r="4.5"/>'
TRAILER_BOX = f"""<dialog class="tv" id="tv" aria-label="The Lanternhall trailer"><div class="tv-frame">
<svg class="tv-lamp" viewBox="0 0 64 84" aria-hidden="true"><circle cx="32" cy="7" r="5"/><path d="M32 12v6M20 30h24l-6-12H26zM18 30h28M21 30v34M43 30v34M32 30v7M17 64h30l-4 9H21z"/><path class="fl" d="M32 40c6 7 7 11 7 14a7 7 0 0 1-14 0c0-4 3-6 7-14z"/></svg>
{"".join(f'<svg class="tv-c c{i}" viewBox="0 0 64 64" aria-hidden="true">{_CORNER}</svg>' for i in range(4))}
<div class="tv-v" id="tv-v"></div>
<div class="tv-foot"><span>Light your lantern. Brave the keep.</span><a href="{TRAILER}" target="_blank" rel="noopener">Open on YouTube</a><button type="button" id="tv-x">Close</button></div>
</div></dialog>
<script>
(function(){{var d=document.getElementById('tv'),v=document.getElementById('tv-v');if(!d||!d.showModal)return;
function shut(){{v.replaceChildren();d.close()}}
document.querySelectorAll('a[data-tv]').forEach(function(a){{a.addEventListener('click',function(e){{if(e.ctrlKey||e.metaKey||e.shiftKey||e.button)return;e.preventDefault();
var f=document.createElement('iframe');f.src='https://www.youtube-nocookie.com/embed/{TRAILER_ID}?autoplay=1&rel=0&playsinline=1';f.title='Lanternhall trailer';f.allow='autoplay; encrypted-media; fullscreen; picture-in-picture';f.allowFullscreen=true;f.referrerPolicy='strict-origin-when-cross-origin';
v.replaceChildren(f);d.showModal();document.documentElement.style.overflow='hidden'}})}});
d.addEventListener('close',function(){{v.replaceChildren();document.documentElement.style.overflow=''}});
d.addEventListener('click',function(e){{if(e.target===d)shut()}});document.getElementById('tv-x').addEventListener('click',shut)}})();
</script>
"""

VERSION = (f'<a class="ver" href="updates.html">v{LATEST["version"]} {LATEST.get("channel", "")} &middot; Release notes</a>' if LATEST else "")

FOOT = f"""<footer><div class="foot-in">
<span>&copy; 2026 Nicholas Scheetz, d/b/a Lanternhall Games. Lanternhall&trade;</span>{VERSION}
<nav><a href="support.html">Support</a><a href="privacy.html">Privacy</a><a href="terms.html">Terms</a><a href="press.html">Press</a><a href="{SHOP}">Shop</a><a href="{GAMES}">Our games</a><a href="{YT}" aria-label="Lanternhall on YouTube">YouTube</a><a href="{TWITCH}" aria-label="Lanternhall on Twitch">Twitch</a><a href="{X_URL}" aria-label="Lanternhall on X">X</a><a href="{INSTAGRAM}" aria-label="Lanternhall on Instagram">Instagram</a><a href="{TIKTOK}" aria-label="Lanternhall on TikTok">TikTok</a><a href="{FACEBOOK}" aria-label="Lanternhall on Facebook">Facebook</a><a href="{DISCORD}" aria-label="Join the Lanternhall Discord">Discord</a><a href="mailto:{MAIL}">{MAIL}</a></nav>
</div></footer>
</body></html>
"""

INDEX = head("Lanternhall: co-op VR quests for Meta Quest",
             "Lanternhall is a four-player co-op VR quest game for Meta Quest 3 and 3S. Light your lantern and brave Cinderkeep.",
             "index.html") + f"""
<div class="hero"><img src="assets/hero.jpg" alt="The Threshold crossroads at dawn, leading to the glowing Sanctuary Doors of Lanternhall"></div>
<div class="tagline">
<h1>Light your lantern. Brave the keep.</h1>
<a class="demo" href="{DEMO_URL}"><img src="assets/demo-road.jpg" alt="A lit lantern beside a dark forest road, under the Lanternhall wordmark" width="1200" height="630">
<span class="demo-t"><b>Before the hall was lit</b><span>One lantern, one dark road, and a stone king at the end of it. A short tale you play right here in your browser.
Free, with nothing to install.</span><span class="btn">Play the demo</span><small>Best on a computer, with sound on</small></span></a>
<h2 class="ways-h">Two ways to play</h2>
<div class="ways">
<div class="card way"><h3>🥽 Meta Quest (VR)</h3><p class="way-for">Quest 3 and 3S</p>
<p>A four-player co-op VR quest game for Meta Quest. Gather your party in Lanternhall, step onto the gate stone,
and fight your way through Cinderkeep to the throne of the Emberking.</p>
<div class="cta"><a class="btn" href="{QUEST_BETA_URL}">Join the beta</a><a class="btn ghost" href="{TRAILER}" data-tv>Watch the trailer</a><a class="btn ghost" href="support.html">Support &amp; FAQ</a></div>
<span class="badge">Open beta now &middot; full release February 1</span></div>
<div class="card way"><h3>🎮 Roblox</h3><p class="way-for">PC, phone and tablet</p>
<p>The same hall and the same quests, built for Roblox. Gather your party in Lanternhall and fight through Cinderkeep
with mouse or touch.</p>
{ROBLOX_CTA}<span class="badge">Out now on Roblox</span></div>
</div>
<div class="cta"><a class="btn" href="{DISCORD}">💬 Join the Discord</a><a class="btn ghost" href="guide.html">📖 Read the Bearer's Guide</a></div>
</div>
<main>
<section>
<h2>Watch the trailer</h2>
<a class="trailer" href="{TRAILER}" data-tv aria-label="Watch the Lanternhall trailer, 90 seconds"><img src="assets/trailer.jpg" alt="A hooded lantern bearer faces the crowned Emberking in his throne room, under the Lanternhall wordmark" width="1600" height="900"><span class="play" aria-hidden="true"></span><span class="len">1:30</span></a>
</section>
<section>
<h2>The quest</h2>
<div class="grid">
<div class="card"><h3>Four friends, one keep</h3><p>Team up with up to three friends. Swords, shields, bows and torches, real hand-to-hand
VR combat, and a party that falls if you don't watch each other's backs.</p></div>
<div class="card"><h3>A castle full of puzzles</h3><p>Turn the boiler valves, ride the Belfry lift, ring the great bell and
solve the Gallery of Kings, about half an hour of handcrafted rooms from the Gatehouse to the throne.</p></div>
<div class="card"><h3>The Emberking</h3><p>A three-phase boss fight. Stagger him, strike the crown, dodge his turrets
and win the Emberking's Crown for your avatar.</p></div>
<div class="card"><h3>The First King</h3><p>In the Gallery of Kings a giant stone king wakes, crushes his own statues and
turns on you. Break his glowing joints, climb his back when he kneels and strike the rune.</p></div>
<div class="card"><h3>&#x1F525; The Ember Pit</h3><p>Step through the iron gate in the Main Hall and survive wave after wave of the keep's
fiercest: Cindershanks, archers, bats, knights, gold turrets and a boss every fifth wave. Clear 15 waves free. Each week
brings a Weekly Trial, where the Pit breaks open and grows as the waves climb, and a Weekly Challenge with its own rule.</p></div>
<div class="card"><h3>Your Lantern Folk</h3><p>Dress your avatar in the Robing Room: hair, hats, tunics, colours and frames.
Play on Normal, or swear the Oath for one-hit Hard mode and Ironheart rewards.</p></div>
<div class="card"><h3>&#x1F319; Veilmoor</h3><p>Behind a door the hall kept sealed lies a moor where the moon will not set and a lord who cannot sleep. Your party
carries the hall's flame to the top of his tower, and bats hunt whoever holds it. Open now on Roblox and in the Quest Beta.</p></div>
<div class="card"><h3>Fair money</h3><p>On Quest, Lanternhall is free to play. Gold comes from play, and every look in the Lantern Shop can be bought
with it. No premium currency, no subscription, and money never buys power.</p></div>
</div>
</section>
<section>
<h2>From the hall and beyond its gates</h2>
<div class="shots">
<figure><img src="assets/shot-great-hall.jpg" alt="Four Lantern Folk wave around the great lantern in the main hall of Lanternhall" loading="lazy"><figcaption>The Great Hall</figcaption></figure>
<figure><img src="assets/shot-ashen-hall.jpg" alt="Three Lantern Folk with swords and shields meet a Hulker and Cindershanks in the Ashen Hall" loading="lazy"><figcaption>The Ashen Hall</figcaption></figure>
<figure><img src="assets/shot-emberking-fight.jpg" alt="A party of four faces the crowned Emberking in his throne dome" loading="lazy"><figcaption>The Emberking</figcaption></figure>
<figure><img src="assets/shot-ember-pit.jpg" alt="A lightning arrow bursts on a Hulker beside the wave brazier in the Ember Pit" loading="lazy"><figcaption>The Ember Pit</figcaption></figure>
<figure><img src="assets/shot-weekly-trial.jpg" alt="A party holds the grown Ember Pit, its far wall broken open, in the Weekly Trial" loading="lazy"><figcaption>The Weekly Trial</figcaption></figure>
<figure><img src="assets/shot-veilmoor.jpg" alt="Three Lantern Folk carry a lantern up a moonlit moor road as wolves and bats close in" loading="lazy"><figcaption>Veilmoor, now in the Quest Beta</figcaption></figure>
<figure><img src="assets/shot-threshold.jpg" alt="The Threshold forest crossroads at dawn leading to the glowing Sanctuary Doors of Lanternhall" loading="lazy"><figcaption>The Threshold</figcaption></figure>
<figure><img src="assets/shot-king.jpg" alt="The newly carved stone First King towering beside the Emberking and the Lamplighter" loading="lazy"><figcaption>The First King</figcaption></figure>
<figure><img src="assets/shot-warden.jpg" alt="The Clockwork Warden aiming his repeating clockwork crossbow" loading="lazy"><figcaption>The Clockwork Warden</figcaption></figure>
<figure><img src="assets/shot-pets.jpg" alt="The Mossling, Ember Moth, Wisp and Cinderwing Pup perched together" loading="lazy"><figcaption>Companions of the Hall</figcaption></figure>
<figure><img src="assets/shot-hats.jpg" alt="Handcrafted hats and crowns of Lanternhall" loading="lazy"><figcaption>Hats &amp; Crowns</figcaption></figure>
<figure><img src="assets/shot-lanterns.jpg" alt="Glowing paper sky lanterns drifting upward from the Lantern Hall" loading="lazy"><figcaption>The Lantern Release</figcaption></figure>
</div>
</section>
<section>
<h2>Wares of the Hall</h2>
<p class="shop-lede">Shirts and stickers from Cinderkeep, printed to order and shipped by our print partner.</p>
<div class="shop">
<a href="{SHOP}"><img src="assets/shop-emberking.jpg" alt="Cream shirt with the Emberking in his armour" loading="lazy"><span>The Emberking</span></a>
<a href="{SHOP}"><img src="assets/shop-lamplighter.jpg" alt="Cream shirt with the hooded Lamplighter and his lantern staff" loading="lazy"><span>The Lamplighter</span></a>
<a href="{SHOP}"><img src="assets/shop-lantern-logo.jpg" alt="Black shirt with the gold Lanternhall lantern logo" loading="lazy"><span>The Lantern Logo</span></a>
<a href="{SHOP}"><img src="assets/shop-sticker-sheet.jpg" alt="Sticker sheet: the Great Bell, Cindershank, Emberking Slayer, Party of Four and more" loading="lazy"><span>Cinderkeep Sticker Sheet</span></a>
</div>
<div class="cta"><a class="btn" href="{SHOP}">Visit the shop</a></div>
</section>
<section>
<h2>At a glance</h2><ul class="specs">
<li>Meta Quest 3 &amp; 3S</li><li>1&ndash;4 player co-op</li><li>Hubs of up to 8</li><li>Voice chat</li>
<li>Standing or seated</li><li>Snap or smooth turning</li><li>Left- or right-handed</li><li>Normal &amp; Hard</li><li>Wave mode</li>
</ul>
</section>
</main>
""" + TRAILER_BOX + FOOT

SUPPORT = head("Support: Lanternhall", "Help, FAQ and contact for Lanternhall.", "support.html") + f"""
<main class="doc">
<h1>Support</h1>
<p class="meta">Stuck, found a bug, or need to report a player? Email <a href="mailto:{MAIL}">{MAIL}</a>.
Include your in-game name, your headset (Quest 3 or 3S) and what happened. Screenshots or a short clip help a lot.</p>
<p>Questions, bugs or ideas? Come and talk to us and other players in our Discord. Please send reports about a player by email or from the game, not in Discord.</p>
<div class="cta"><a class="btn" href="{DISCORD}">💬 Join the Discord</a><a class="btn ghost" href="mailto:{MAIL}">Email support</a></div>

<h2>Frequently asked</h2>
<details><summary>How do I play with friends?</summary>
<p>At the Fellowship Board in Lanternhall, choose <b>Private Hall</b>. Your hall gets a six-rune code. Friends choose
<b>Join by Code</b> and enter it. Or everyone presses <b>Quick Play</b> to join an open hall. The same menu is on your wrist.</p></details>
<details><summary>How do we start the quest together?</summary>
<p>Walk to the Cinderkeep gate and stand on the gate stone together. Up to four of you go in as a party, into your own quest room,
and you come back to Lanternhall together afterwards.</p></details>
<details><summary>The board says it can't connect.</summary>
<p>Check that your headset is online, then press <b>Sign in again</b> on the network page of your wrist menu. The board's corner
shows the reason if it still fails. Please include that message if you email us.</p></details>
<details><summary>Can I play seated, or with my left hand?</summary>
<p>Yes. Open your wrist menu, go to <b>Comfort</b>, and choose standing or seated, snap or smooth turning, and your sword hand.
<b>Redo Setup</b> on the same page walks you through the first-time setup again.</p></details>
<details><summary>How do I mute or report someone?</summary>
<p>Open your wrist menu's <b>Fellowship</b> tab (or poke a name on the Fellowship Board) and poke the player. Their card has
<b>Mute</b> (you stop hearing them, only for you), <b>Block</b> (their voice, emotes and name are hidden from you, and you won't
be matched into their halls), <b>Report</b> and, if you are the hall's host, <b>Show the Door</b> (they leave and can't come back
to that hall for 15 minutes). Nobody is told that you muted or blocked them.</p>
<p>A report is kept on your headset and, where available, sent to us at once. You can also send it yourself from the
Settings Book's <b>Safety</b> page: it opens a page that lets you copy it or email it to <a href="mailto:{MAIL}">{MAIL}</a>.
Please don't post reports in public channels. Meta's own reporting tools on your headset work too.</p></details>
<details><summary>Is my progress saved?</summary>
<p>Your level, unlocks and settings are saved on your headset. Uninstalling the game or clearing its data removes them.</p></details>
</main>
""" + FOOT

PRIVACY = head("Privacy Policy: Lanternhall", "How Lanternhall handles your information, on Meta Quest, on Roblox and on this website.",
               "privacy.html", note=DRAFT_NOTE) + f"""
<main class="doc">
<h1>Privacy Policy</h1>
<p class="meta">Lanternhall &middot; Effective January 1, 2027</p>

<p>This policy covers Lanternhall on Meta Quest (VR), Lanternhall on Roblox, this website (lanternhallvr.com), our browser demo
(play.lanternhallvr.com) and our support
email. It explains what information we handle, why, who else handles it, how long we keep it and what you can do about it.
We keep it short because we collect very little.</p>

<h2>Who we are</h2>
<p>Lanternhall is made and run by Nicholas Scheetz, doing business as Lanternhall Games ("we" or "us"). We are responsible
for the information described here. Contact: <a href="mailto:{MAIL}">{MAIL}</a>.</p>

<h2>The short version</h2>
<ul>
<li>No ads. We never sell your information or share it for advertising.</li>
<li>No accounts or passwords with us. We never ask for your real name, address, birthday or payment details.
Purchases are handled by the platform (Roblox or Meta).</li>
<li>We don't record voice chat.</li>
<li>What we keep is mostly game progress, tied to your platform's player ID or a random one.</li>
<li>On Roblox, letters to us are picked from fixed lists: nothing you type is sent. Letters are sorted with the help of an AI
service (Anthropic's Claude).</li>
</ul>

<h2>Lanternhall on Meta Quest (VR)</h2>
<ul>
<li><b>Player name.</b> The name you choose in the game is shown to other players in the same hall or quest.
Names are filtered for offensive words.</li>
<li><b>Player ID and signing in.</b> To play online, the game signs in to Unity Gaming Services, which gives you a random
player ID. The game links that ID to your Meta account, so that your progress can follow you to another headset. To do this it
uses your Meta user ID (a number) and a one-time proof from Meta. We don't receive your email, real name or password.</li>
<li><b>Your progress (account save).</b> When you play online, a copy of your progress is kept with Unity Gaming Services (Cloud
Save) under your player ID: your Gold, the looks and relics you own, your Lantern Pass level, your unlocks and trophies, how many
runs you have played and won, any Supporter Pack you own, and your Meta user ID. When a run ends, the game sends a short summary
of it: which quest or Pit, when, how long each part took, how far you got, how many were in your party, the coins, XP and unlocks
you earned, your in-game name and the game's build number. When you start the game and when a run ends, we also save the game's version and
the time, so we can count how many people play each version. We are testing this now, so for the moment it is only a copy, and the
save on your headset stays in charge. Later it will also keep your look and comfort settings, your personal bests and your
blocked list. Your height, stick and volume settings stay on your headset.</li>
<li><b>Checks for fair play.</b> Our code on Unity's servers (Cloud Code) checks each run before it counts Gold or XP, and signs
what it grants. Once the server's copy is in charge, a save that has been edited is reset to that copy. We may keep a player off
the leaderboards if their results can't be real.</li>
<li><b>Multiplayer connection data.</b> When you join a hall or quest, Unity's multiplayer services (Lobby, Relay and
Distributed Authority) process connection details such as your IP address, hall codes and session details, and the in-game
state (positions, actions) needed to keep players in sync.</li>
<li><b>Voice chat.</b> If you allow microphone access, your voice is sent live to the other players in your hall or party
through Unity's Vivox service. We don't record it. You can deny the microphone and still play.</li>
<li><b>On your headset.</b> Your progress, unlocks, avatar look, settings and records are stored on your headset. What
also goes online is described under "Your progress" above and "Leaderboards" below. The game also keeps a small technical log on your headset to help
diagnose connection problems. It is not uploaded.</li>
<li><b>Leaderboards.</b> When you play online and finish a run that counts for a board (a Weekly Pit Trial, a Weekly Challenge,
an Endless Pit run, a free Pit run that clears wave 15, or a Cinderkeep victory), the game posts your result to Unity Gaming
Services Leaderboards. Each entry holds your player ID, your in-game name as other players see it, the result (the
wave reached, the time, or both), how many players were in your party, the game's build number, and the week (on the weekly
boards) or the date (on the all-time boards). A Cinderkeep entry also says whether you took the Ironheart oath. Each player posts
only their own entry: the game never sends the names of the rest of your party. Other players see your name, your result and
your party size (and, for Cinderkeep, the date and the oath). The player ID is never shown; the game uses it to mark your own row
and to hide the names of players you have blocked. If you finish offline, your best result waits on your headset and is posted
the next time you're online (a weekly result only until that week's board resets). Test runs are never posted.</li>
<li><b>Player reports.</b> A report holds the reason you chose, the time, the game version, where it happened (hub, quest or
Pit, the hall code and session), how many players were there, and the in-game name and player ID of you and of the
player you reported. It never holds voice recordings. The full report is kept on your headset. Where available, the game also
files it with Unity's Moderation service, which receives only your player ID, the reported player's player
ID and the reason. The full report reaches us only if you send it yourself, by email or as a direct message to a moderator
(the report page on this website reads it in your browser and does not send it anywhere).</li>
<li><b>Meta's Report button.</b> On Quest you can also report a player from Meta's own menu. That report goes through Meta's
reporting service to an encrypted inbox that only we can open. It holds the reason you pick and anything else you fill in on
Meta's form.</li>
<li><b>The letterbox on Meta Quest.</b> If you write to us from the Makers' Post in the hall or the letterbox page of your Wayglass,
we receive: the kind of letter (bug, idea or other) and any quick choices you tapped; your words, up to 300 characters, after the
game's own word filter has blanked out rude words and replaced anything that looks like an email address, a web link or a long
number; the game version and build; your headset model (Quest 3, Quest 3S or other); where in the game you were (the room or
quest, the area, and your rough position and facing); how many players were with you and whether you were online or solo; the
game's frame rate over the last few seconds; your four comfort settings; and, if the game hit an error that session, the type of
error and where in our code it happened (never its message). Quest has no Roblox-style text filter, so please don't write names,
places or numbers of your own.</li>
<li>To stop spam, the game sends a short-lived sign-in token from Unity with each letter. Our relay checks it with Unity and turns
your Unity player ID into a pseudonymous tag (a keyed hash, as on Roblox). The letter keeps only the tag, never the player
ID, your name, your hall code, your voice or anything about other players. Your IP address is used, in scrambled form, only to
limit how many letters can be sent, and is not kept with the letter. Your Wayglass's Safety page shows your tag, so you can quote it
to us if you want your letters deleted.</li>
<li>Letters travel through our relay on Cloudflare and are kept as items in a private GitHub repository, with a short alert (without
your words) in a private Discord channel. If GitHub is unavailable, the whole letter goes to that Discord channel and to our email
(sent with Resend) instead. To sort letters, our triage tool sends each one, as kept on GitHub, to Anthropic's Claude AI (see
"Who processes it"). The GitHub items are deleted after 12 months, and the other copies within 12 months. If the game can't reach
the relay when you post, that letter waits on your headset and is sent the next time you're online, or dropped after 7 days.</li>
<li><b>Hall news.</b> The game reads a small public notice file (<code>notice.json</code>) from this website when it starts and
every few minutes while you play. Nothing about you is sent with it beyond what any web request carries (such as your IP
address, seen by GitHub Pages, which hosts this site). Offline, it is skipped.</li>
<li><b>Ban list.</b> To keep players safe, the game also reads a small public list (<code>bans.txt</code>) from this website, in the
same way as the hall news. It holds only scrambled codes made from the player IDs or Meta user IDs of banned accounts, and when
each ban ends: no names and no reasons. The game compares the list with your own IDs on your headset, and the host's game compares
it with the player IDs in the hall. If you are banned, we keep your player ID, your Meta user ID if we have it, your in-game name,
the reason and the evidence privately, so that we can answer an appeal.</li>
<li><b>Engine data.</b> Unity Analytics and Unity's cloud crash reporting are turned off in the game. The Unity engine itself
may still send Unity basic anonymous technical data, such as your device's hardware details.</li>
<li><b>Meta.</b> The game is distributed through the Meta Horizon Store, so Meta's terms and privacy policy cover your Meta account,
anything you get from the store and the store itself. The game uses Meta's platform features for three things: to check that your account
owns the game, to link your progress to your Meta account (see "Player ID and signing in"), and to run the in-game shop (item prices, buying an add-on, and which add-ons you own). Meta answers with a yes or no, the
prices and a list of the add-ons you own with their purchase details. We use these only to unlock what you own. The purchase details stay on your headset. When the Supporter
Pack is available, the name of a Pack you own is kept with your account save, and our code on Unity's servers uses your Meta user ID to ask Meta
whether you own it. Other players will see your gilded relics and your Supporter mark. For the Friends page, the game asks Meta for your
friends list (their names, whether they are online and which hall they are in) and the people you have blocked, and tells Meta which hall
you are in so that friends can join you. Your friends list is used only on your headset: we don't receive or keep it. The game doesn't
ask Meta for your age. Meta handles the checkout and payment: we never see your card or billing details.</li>
</ul>

<h2>Lanternhall on Roblox</h2>
<ul>
<li><b>Your Roblox account.</b> You play with your Roblox account. Like every Roblox experience, the game receives your Roblox
user ID, username and display name from Roblox. We never see your email, phone number, birthday, password or payment details.</li>
<li><b>Your save.</b> Kept in Roblox's own storage (DataStores) under your Roblox user ID: coins, XP and level, unlocks and
cosmetics, settings (including whether your name is hidden on the boards), your emote wheel, your best times and best Ember Pit
wave, your last five victories (with the display names and Roblox user IDs of that party, and which of them chose to hide their
name), weekly deeds, which badges, honours and one-time notices you've had, the title you picked, guide and codex progress (such
as how many of each foe you've met), how many sky lanterns you've released, which hall news you've read, when you last saw the
hall wake, any bag of coins you dropped and haven't picked up yet (with where it lies in the game), and the purchase IDs of shop
items already given to you (so a purchase is never granted twice).</li>
<li><b>Leaderboards.</b> The game keeps these boards in Roblox's storage: the all-time Ember Pit ladders and the all-time
Swiftest Fellowships board (each row holds the party's display names, the wave or time, the party size and the date); the
Weekly Pit Trial and the weekly Pit Challenge board (each player's or party's best wave and time that week); this week's
Swiftest board, with a record of each week's fellowship (the party's display names); and the Sunforged roll (how many players
have earned the Sunforged honour, and the display names of the latest three). Every board also keeps the Roblox user ID of
each player on it, including every member of a party, so that we can find and erase their data; the IDs are never shown.
Other players can see the display names on the boards, on the honour banners and on the hall's wall of past victories.</li>
<li><b>Hiding your name.</b> Turn on <b>Hide My Name on Boards</b> (Wayglass &gt; Comfort) and the boards, banners and
open-halls list that other players see show "a hidden bearer" in place of your name, on every server, including older rows
that keep your user ID. You still see your own name. It doesn't hide your name plate or your name from players in the same
server as you. So that every server can honour it, the game reads this one setting from your save. <b>Streamer Mode</b> is
different: it hides names on your own screen only and doesn't change what others see.</li>
<li><b>Halls.</b> While a hall is open, its name (such as "Ana's Hall", after the player who opened it, unless its keeper
renamed it through Roblox's text filter), code, player count and game version are listed in Roblox's temporary storage
(MemoryStore) so others can find it. If that player hides their name on the boards, the hall is listed as "A hall of
Lanternhall" instead. The listing expires soon after the hall closes.</li>
<li><b>Chat, voice, blocking and reporting.</b> Text chat, voice chat (where Roblox allows it), blocking and reporting are
Roblox's own features, run by Roblox under its rules. The game reads your Roblox block list only to hide blocked players'
names from you.</li>
<li><b>Kicks and bans.</b> Bans use Roblox's own ban system: Roblox stores the ban and its reason. A kick just removes a player
from the server.</li>
<li><b>The letterbox.</b> You can write to us with the in-game letterbox ("Word to the Makers", in the Wayglass or at the
Makers' Post in the hall). You don't type anything: you pick from fixed lists (the kind of letter: bug, idea or other; where in
the game; and a short choice), and there is nowhere to type, so nothing you write is ever sent. With your picks we receive the
game and place version, the server ID, the area you were in, the kind of hall, how many players were in the server, your device
type (touch, gamepad or keyboard) and screen size, and your Roblox user ID. Our relay on Cloudflare receives the user ID and at
once replaces it with a pseudonymous tag: a keyed hash of your user ID that lets us group one player's letters. The relay doesn't
keep the user ID itself. Without our secret key the tag can't be turned back into your user ID, but we can work out the tag from
a user ID we already have (that is how we find a player's letters to delete them), so it is pseudonymous, not anonymous. Letters
are kept as items in a private GitHub repository, with a short alert (your picks and a link) in a private Discord channel. If
GitHub is unavailable, the whole letter goes to that Discord channel and to our email (sent with Resend) instead. To sort
letters, our triage tool sends each one, as kept on GitHub, to Anthropic's Claude AI (see "Who processes it"). The GitHub items
are deleted after 12 months, and the other copies within 12 months.</li>
<li><b>Analytics.</b> We use Roblox's built-in analytics to see how the game is going. Roblox ties these events to your account
in its own systems and shows us totals and trends in its Creator Dashboard. They hold no names and nothing typed. We record:
<b>funnels</b> (which steps of the first-time tutorial new players reach, how far Ember Pit runs get wave by wave, and whether
players open, try on or buy in the Looks shop); <b>economy events</b> (gold earned and spent, and where, and Looks bought,
given or rented); and <b>custom events</b> (how Ember Pit runs end, with the mode and party size; the Lamplighter's guide
steps; how long the hall's wake-up and boss introductions ran and whether they were watched or skipped; sky lanterns released;
honours earned; titles picked; Looks rented; featured Looks bought; and whether a player is new or returning). Test runs are
not counted.</li>
<li><b>Badges and purchases.</b> Badges are awarded through Roblox. Game passes and items in the Lantern Shop are bought with
Robux through Roblox, which handles the payment and tells the game what you bought.</li>
<li><b>Hall news.</b> The game's servers read the same public notice file from this website. Nothing about you is sent.</li>
</ul>

<h2>This website</h2>
<ul>
<li>This site is hosted by GitHub Pages. Like any web host, GitHub receives your IP address and browser details when you
visit, and may keep them in its logs.</li>
<li>The site's lettering comes from Google Fonts, so your browser also asks Google's servers for it, which sends Google your IP
address and browser details.</li>
<li>Our domain's DNS is provided by Cloudflare.</li>
<li>We use no cookies, no analytics and no trackers of our own on this site.</li>
<li>The trailer is shown by YouTube's player in its privacy-enhanced mode. It is only loaded when you press play; from then on
YouTube (Google) receives your IP address and browser details, and its own privacy policy applies.</li>
<li>Links to YouTube, Discord, Roblox and Meta take you to their sites, where their own privacy policies apply.</li>
</ul>

<h2>The browser demo</h2>
<p>"The Last Lit Door" at play.lanternhallvr.com needs no account and sets no cookies.</p>
<ul>
<li><b>How far players get.</b> When a player first reaches a place in the demo, such as the gate or the First King, the page
tells our server the name of that place. We keep the place and the time, and nothing that says who it was: no IP address, no
browser details and no ID. We can count how many players reached the gate, but we can't tell which of them went on. We keep
these counts while the demo is online.</li>
<li><b>Your settings and your name in the ledger</b> are kept in your own browser and never sent to us. Clearing the site's data
in your browser removes them.</li>
<li><b>Hosting.</b> The demo runs on our own server behind Cloudflare. Cloudflare receives your IP address and browser details, as
any web host does. Our server uses them to answer your browser, but keeps no log of who visits.</li>
</ul>

<h2>Support email</h2>
<p>Mail to <a href="mailto:{MAIL}">{MAIL}</a> is received by Cloudflare Email Routing and delivered to our inbox, which Google
(Gmail) hosts. Our replies are sent through Resend. We keep what you send us (your address, your message and anything attached)
as long as we need it to handle your request, and then for up to 12 months.</p>

<h2>Steam (coming later)</h2>
<p>We plan a PC version on Steam. If it ships, Valve will share your Steam account ID and Steam name with the game so it can
save your progress and show your name to other players, and will store your Steam achievements and stats. Purchases there are
handled by Valve. We will update this policy before it launches.</p>

<h2>Why we use it</h2>
<ul>
<li><b>To run the game you chose to play:</b> saves, multiplayer, voice chat, leaderboards and purchases.</li>
<li><b>To keep players safe:</b> reports, blocks, kicks and bans.</li>
<li><b>To fix and improve the game:</b> letters, support email and the totals from Roblox's analytics.</li>
</ul>
<p>Under the EU and UK GDPR, our legal bases are performing our agreement with you (running the game), our legitimate interests
in safety, fixing bugs and improving the game, and your consent for the microphone, which you can withdraw at any time.</p>

<h2>Who processes it</h2>
<ul>
<li><b>Meta</b>: the Quest headset and the Meta Horizon Store (<a href="https://www.meta.com/legal/privacy-policy/">privacy policy</a>).</li>
<li><b>Roblox</b>: the Roblox platform, saves, leaderboards, chat, badges, purchases and analytics
(<a href="https://www.roblox.com/info/privacy">privacy policy</a>).</li>
<li><b>Unity</b>: the Quest version's sign-in, account saves (Cloud Save), run checks (Cloud Code), multiplayer, Vivox voice chat, Moderation and Leaderboards, and the game engine
(<a href="https://unity.com/legal/game-player-and-app-user-privacy-policy">privacy policy</a>).</li>
<li><b>Cloudflare</b>: the letterbox relay, the browser demo's connection to our server, our domain's DNS and incoming email (<a href="https://www.cloudflare.com/privacypolicy/">privacy policy</a>).</li>
<li><b>GitHub</b>: hosts this website and keeps letterbox letters in a private repository
(<a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">privacy statement</a>).</li>
<li><b>Discord</b>: letterbox alerts in our private channel (and a whole letter if GitHub is unavailable), and any message you send us there (<a href="https://discord.com/privacy">privacy policy</a>).</li>
<li><b>Anthropic</b>: our triage tool sends each letterbox letter, and each bug report from our Discord that we copy into our
private GitHub repository, to Anthropic's Claude AI, which suggests what kind of problem it is, how serious it is and where in
our code to look. For a letter, Anthropic receives what the letter holds as kept on GitHub (described above): the picks or
your filtered words, the pseudonymous tag (never your user ID or name), and the game details sent with it. It also receives
the titles of our other open reports and parts of our own code (<a href="https://www.anthropic.com/legal/privacy">privacy policy</a>).</li>
<li><b>Resend</b>: sends our email replies and backup copies of letters (<a href="https://resend.com/legal/privacy-policy">privacy policy</a>).</li>
<li><b>Google</b>: Google Fonts on this website and our support inbox (<a href="https://policies.google.com/privacy">privacy policy</a>).</li>
<li><b>Fourthwall</b>: runs our merch shop (<a href="{SHOP}">lanternhall-shop.fourthwall.com</a>). When you buy there, Fourthwall and its print partners handle your order, payment and shipping details; we see the order so we can help with it (<a href="https://fourthwall.com/privacy">privacy policy</a>).</li>
</ul>
<p>These companies may process information in the United States and other countries. We share information only with them,
only for the purposes above, or when the law requires it.</p>

<h2>How long we keep it</h2>
<ul>
<li><b>Letterbox letters:</b> the items in our private GitHub repository (with the triage tool's note on each) are deleted
after 12 months. The Discord alerts, any copies sent to Discord or our email when GitHub was unavailable, and the triage
tool's own one-line summaries are deleted within 12 months.</li>
<li><b>Support email:</b> as long as we need it to handle your request, then up to 12 months.</li>
<li><b>Roblox saves:</b> until you ask us to delete them, or Roblox tells us your account's data must be erased (for example,
after you delete your Roblox account).</li>
<li><b>Roblox leaderboards:</b> the weekly boards (the Weekly Pit Trial, the Pit Challenge board, this week's Swiftest board
and its fellowship record) are deleted after 8 weeks. On the all-time boards a row stays until faster runs push it off, and
the Sunforged roll keeps only the latest three names. Other board data is kept while the game runs, unless it is erased.</li>
<li><b>Roblox's version history:</b> Roblox keeps earlier versions of stored data for 30 days, so something we delete or
change can remain in Roblox's version history for up to 30 days before Roblox removes it.</li>
<li><b>Hall listings on Roblox:</b> gone within an hour of the hall closing.</li>
<li><b>Quest data on your headset:</b> until you uninstall the game or clear its data. Your player ID and any report
filed with Unity are kept by Unity under its own policy; ask us and we will request their deletion.</li>
<li><b>Quest account save:</b> while the game runs, or until you ask us to delete it. We may also keep encrypted backup copies, for
up to 12 months each. When you ask, we delete your save from Unity and from our backups within 30 days.</li>
<li><b>Quest leaderboards:</b> the Weekly Pit Trial and Weekly Challenge boards start fresh every Monday at midnight (UTC). Unity
keeps each finished week as an archive, which the game reads to show where you placed in past weeks. The all-time boards keep
each player's best result. Board entries are kept while the game runs, unless you ask us to remove them.</li>
</ul>

<h2>Children</h2>
<ul>
<li><b>Roblox:</b> the Roblox version is open to players of all ages, including under 13, through Roblox's own accounts, age
checks and parental controls. Roblox doesn't tell the game a player's age, so everything below applies to every player. We
collect no personal information directly from children beyond what Roblox provides to every experience: the Roblox user ID
and display name are used in the game for saves and boards, and any player can hide their name from the boards others see.
The letterbox takes only picks from fixed lists, never typed words, and a letter keeps only a pseudonymous tag in place of the
user ID. Analytics hold no names and nothing typed. The game never asks players for their real name, contact details or
photos.</li>
<li><b>Meta Quest:</b> the Quest version is for teens and adults and follows Meta's age requirements for Meta accounts. It is
not directed to children under 13.</li>
<li><b>Parents:</b> email <a href="mailto:{MAIL}">{MAIL}</a> to ask what we hold about your child or to have it deleted. For
Roblox, tell us your child's Roblox username so we can find their save.</li>
</ul>

<h2>Your rights</h2>
<p>Wherever you live, you can ask us for a copy of the information we hold about you, and ask us to correct or delete it. Email
<a href="mailto:{MAIL}">{MAIL}</a>. We may ask for something that shows the account is yours, and we will answer within a month.</p>
<ul>
<li><b>Deleting your data on Roblox:</b> deleting your Roblox account makes Roblox send us an erasure notice, or you can email
us your Roblox username. Either way, we delete your save and your letters (found by their tag), and remove your user ID and
name from every board, from other players' rows and from other players' saves (where your name is listed in their past
victories). Older rows saved without user IDs are matched by name and checked by hand. Roblox's version history may hold
earlier copies for up to 30 days (see "How long we keep it").</li>
<li><b>Deleting your data on Quest:</b> uninstall the game or clear its data to remove everything on your headset, and email us
to have data tied to your player ID, including your account save, deleted. To have your leaderboard entries removed, email us the name you played
under and roughly when, and we will remove your rows from the boards.</li>
<li><b>EU and UK:</b> under the GDPR you also have the right to restrict or object to our use of your information, to data
portability, and to withdraw consent at any time. You can complain to your local data protection authority (in the UK, the
Information Commissioner's Office).</li>
<li><b>US states:</b> if your state gives you privacy rights (such as California, Colorado, Connecticut, Virginia or Texas), you
can ask to know, access, correct and delete your information, and you can use an authorized agent. We don't sell personal
information, share it for targeted advertising, or use it to profile you, and we won't treat you differently for using your
rights.</li>
<li><b>Choices in the game:</b> play offline or deny the microphone on Quest to limit what is shared, and change your Quest
player name at any time.</li>
</ul>

<h2>Keeping it safe</h2>
<p>Service keys are kept as secrets, never in the games. Letters are kept in a private repository, Roblox letters hold only
picks from fixed lists, and Quest letters are filtered before they leave the headset. No system is perfectly secure, but we
keep what we hold small.</p>

<h2>Changes</h2>
<p>If this policy changes, we will update this page and its effective date.</p>

<h2>Contact</h2>
<p>Nicholas Scheetz, doing business as Lanternhall Games: <a href="mailto:{MAIL}">{MAIL}</a>.</p>
</main>
""" + FOOT

TERMS = head("Terms of Use: Lanternhall", "The rules for playing Lanternhall and using this website.", "terms.html",
             note=DRAFT_NOTE) + f"""
<main class="doc">
<h1>Terms of Use</h1>
<p class="meta">Lanternhall &middot; Effective November 27, 2026</p>

<p>These terms cover Lanternhall on Meta Quest, Lanternhall on Roblox, any later versions (such as on Steam) and this website.
By playing or using the site, you agree to them. The platform you play on has its own terms too:
<a href="https://www.roblox.com/info/terms">Roblox's Terms of Use</a>, <a href="https://www.meta.com/legal/supplemental-terms-of-service/">Meta's terms</a>
or <a href="https://store.steampowered.com/subscriber_agreement/">the Steam Subscriber Agreement</a>. Where they cover something,
such as your account or a purchase, the platform's terms come first.</p>

<h2>Who we are</h2>
<p>Lanternhall is made and run by Nicholas Scheetz, doing business as Lanternhall Games ("we" or "us"). Contact:
<a href="mailto:{MAIL}">{MAIL}</a>.</p>

<h2>Play fair, play kind</h2>
<p>Lanternhall is a co-op game, and players of many ages play it. When you play, don't:</p>
<ul>
<li>harass, bully, threaten or spam other players;</li>
<li>use hate speech or attack anyone for who they are;</li>
<li>share personal information, yours or anyone else's (real names, addresses, phone numbers, social accounts), or ask others
for theirs;</li>
<li>cheat: use exploits, hacks, bots or mods that give you an unfair edge or spoil the game for others (if you find a bug, tell
us instead of using it);</li>
<li>post or say anything sexual, violent or otherwise unfit for younger players, or pretend to be us or a moderator;</li>
<li>break the rules of the platform you play on.</li>
</ul>

<h2>Moderation</h2>
<p>The games have report, block and ban systems. To keep play safe we may mute, kick or ban players (for a time or for good),
remove or rename names and other content, and undo progress or items gained by cheating, with or without warning. Hosts of a
hall can also show a player the door. Bans on Roblox use Roblox's own ban system. If you think we got it wrong, email us.</p>

<h2>Virtual items and purchases</h2>
<ul>
<li>Purchases are made through the platform (Robux on Roblox, the Meta Horizon Store, or Steam) and are governed by that
platform's terms.</li>
<li>Coins, cosmetics, passes and other virtual items have no cash value. You get a licence to use them in the game, not
ownership, and they can't be sold, traded or exchanged for money except where the platform allows it.</li>
<li>Refunds follow the platform's rules. We can't issue refunds ourselves.</li>
<li>We may change, rebalance or retire game content as the game is updated.</li>
</ul>

<h2>Your feedback</h2>
<p>If you send us letters, emails, ideas or other feedback, you give us a free, worldwide, permanent licence to use, copy,
change and build on it to improve and promote the games, without payment or credit. Please don't put personal information in
feedback.</p>

<h2>Our content</h2>
<p>Lanternhall&trade; and all game content are &copy; 2026 Nicholas Scheetz, d/b/a Lanternhall Games. Some art, sound and music
are used under licence from their creators. You may play the games for your own personal, non-commercial use. Don't copy, sell,
reverse-engineer or redistribute them, or use our name or content in a way that suggests we endorse you, without our written
permission.</p>

<h2>VR health and safety</h2>
<ul>
<li>Play in a clear space, away from walls, furniture, stairs, people and pets, and keep your play boundary set up.</li>
<li>Take regular breaks. Stop if you feel dizzy, sick, tired or have eye strain, and don't drive or do anything demanding until
you feel well again.</li>
<li>Follow <a href="https://www.meta.com/legal/quest/health-and-safety-warnings/">Meta's health and safety warnings</a>, including
the age rules and the warnings about seizures.</li>
</ul>

<h2>No warranty</h2>
<p>The games and this site are provided "as is" and "as available". To the extent the law allows, we make no promises that they
will be error-free or always online, and online features may change, pause or end.</p>

<h2>Limitation of liability</h2>
<p>To the extent the law allows, we are not liable for indirect, incidental or consequential losses, or for lost data or
progress, and our total liability for any claim is limited to what you paid for Lanternhall in the 12 months before the claim.
Some places don't allow these limits, so they may not apply to you. Nothing in these terms takes away rights that consumer law
gives you and that can't be waived.</p>

<h2>Ending</h2>
<p>You can stop playing at any time. We may suspend or end your access if you break these terms.</p>

<h2>Governing law</h2>
<p>These terms are governed by the laws of the State of Washington, USA, and applicable US federal law, without regard to
conflict-of-law rules. If you live somewhere whose consumer laws give you rights that can't be waived, you keep those rights.</p>

<h2>Changes</h2>
<p>If these terms change, we will update this page and its effective date. Playing after a change means you accept the new
terms.</p>

<h2>Contact</h2>
<p>Nicholas Scheetz, doing business as Lanternhall Games: <a href="mailto:{MAIL}">{MAIL}</a>.</p>
</main>
""" + FOOT

def release_html(r):
    items = "".join(f"<li>{html.escape(b)}</li>" for b in r["bullets"])
    chan = f'<span class="chan">{html.escape(r.get("channel", ""))}</span>' if r.get("channel") else ""
    title = f' &middot; {html.escape(r["title"])}' if r.get("title") else ""
    return (f'<article class="rel" id="v{r["version"]}"><h2>v{r["version"]}{title} {chan}</h2>'
            f'<p class="meta">{html.escape(r.get("date", ""))}</p><ul>{items}</ul></article>')


def roblox_release_html(r):
    items = "".join(f"<li>{html.escape(b)}</li>" for b in r["bullets"])
    title = f' &middot; {html.escape(r["title"])}' if r.get("title") else ""
    return (f'<article class="rel"><h2>v{html.escape(r["version"])}{title} <span class="chan">Roblox</span></h2>'
            f'<p class="meta">{html.escape(r.get("date", ""))}</p><ul>{items}</ul></article>')


def rel_tabs(current):
    """The Quest / Roblox tabs. Each pane carries its own copy, so the shown tab is marked without scripts."""
    tabs = [("quest", "🥽 Meta Quest"), ("roblox", "🎮 Roblox")]
    return ('<nav class="rel-tabs" aria-label="Platform">' + "".join(
        f'<a href="#{k}"{" aria-current=\"true\"" if k == current else ""}>{t}</a>' for k, t in tabs) + "</nav>")


# The Roblox pane shows only when #roblox is the target (CSS :target); otherwise the Quest pane shows, so its #v<version> anchors work.
UPDATES = head("Updates: Lanternhall", "Release notes for Lanternhall, the co-op VR quest game for Meta Quest, and its Roblox version.",
               "updates.html") + f"""
<main class="doc">
<h1>Updates</h1>
<p class="meta">Release notes for every build of Lanternhall, newest first.</p>
<section class="rel-pane" id="roblox">{rel_tabs("roblox")}
<p class="meta">The Roblox version is out now. These are its latest updates.</p>
{"".join(roblox_release_html(r) for r in ROBLOX_RELEASES)}
</section>
<section class="rel-pane" id="quest">{rel_tabs("quest")}
{"".join(release_html(r) for r in RELEASES)}
</section>
</main>
""" + FOOT

# ---------------------------------------------------------------- press.html: the press kit (draft; no nav link until Nick says so)
# Every fact here is on the home page or in the game bible. Roblox is out now (Nick 12-05): the fact sheet links ROBLOX_URL.
# There is no Meta store URL yet.
PRESS_DIR = "assets/press/"
PRESS_SHOTS = [   # (file in assets/press/, caption, alt); the VR shots are in-game pictures of 2026-12-25
    ("lanternhall-vr-emberking-fight.jpg", "A party of four faces the Emberking in his throne dome",
     "Four Lantern Folk with swords and shields face the crowned Emberking"),
    ("lanternhall-vr-great-hall.jpg", "Lanternhall, the hall where every party gathers",
     "Four Lantern Folk wave around the great lantern in the main hall"),
    ("lanternhall-vr-ashen-hall.jpg", "A Hulker leads the charge in the Ashen Hall",
     "Three Lantern Folk meet a Hulker and Cindershanks among the pillars of the Ashen Hall"),
    ("lanternhall-04-first-king.jpg", "The First King wakes in the Gallery of Kings",
     "The giant stone First King on his dais, the Gilded Hulker beside him"),
    ("lanternhall-vr-ember-pit.jpg", "The Laser Bow strikes in the Ember Pit",
     "A lightning arrow bursts on a Hulker beside the wave brazier"),
    ("lanternhall-vr-pit-wave-ten.jpg", "Holding the Ember Pit at wave ten",
     "Three Lantern Folk face an Ironback, a Hulker and Cindershanks at the wave brazier"),
    ("lanternhall-vr-weekly-trial.jpg", "In the Weekly Trial the Pit breaks open and grows",
     "A party fights in the grown Ember Pit, its far wall broken open to the halls behind"),
    ("lanternhall-vr-weekly-challenge.jpg", "The Weekly Challenge has a rule of its own: here, twice the bats",
     "Three bats dive on a party of Lantern Folk beside the brazier"),
    ("lanternhall-vr-veilmoor.jpg", "Veilmoor, now in the Quest Beta",
     "Three Lantern Folk carry a lantern up a moonlit moor road as wolves and bats close in"),
]
# Roblox shots (Studio Play captures, 2026-12-05; raw takes in the Roblox repo's docs/qa/captures/press-0512/).
# (file, caption, alt, img class): "phone" shows the whole phone screen instead of a 16:9 crop.
PRESS_ROBLOX_SHOTS = [
    ("lanternhall-roblox-01-hub.jpg", "Lanternhall, the hall where every party gathers, on Roblox",
     "The Lanternhall atrium on Roblox: the First Lantern on its stone plinth, the hearth and the notice boards", ""),
    ("lanternhall-roblox-02-ashen-hall.jpg", "Torch in hand as a Hulker wakes in the Ashen Hall, on Roblox",
     "A Roblox avatar holds a torch in the Ashen Hall while a Hulker hurls fire and Cindershanks close in", ""),
    ("lanternhall-roblox-03-ember-king.jpg", "Facing the Emberking in his throne dome, on Roblox",
     "The Emberking raises his sword over a Roblox avatar with sword and shield before the throne", ""),
    ("lanternhall-roblox-04-ember-pit.jpg", "Holding the Ember Pit against a wave, on Roblox",
     "A Roblox avatar fights Cindershanks and an Ironback beside the wave brazier in the Ember Pit", ""),
    ("lanternhall-roblox-05-phone.jpg", "The Ember Pit on a phone, with touch controls, on Roblox",
     "Lanternhall on a phone screen: hearts, a joystick and Attack, Shield and Run buttons mid-fight in the Ember Pit", "phone"),
]
PRESS_FACTS = [
    ("Title", "Lanternhall"),
    ("Developer", "Lanternhall"),
    ("Platforms", "Meta Quest 3 and 3S (VR) &middot; Roblox (PC, phone and tablet)"),
    ("Genre", "Co-op quest adventure: sword, shield and bow combat, castle puzzles, boss fights and a wave arena"),
    ("Players", "1&ndash;4 player co-op parties; on Quest, halls hold up to 8"),
    ("Price", "Free to play"),
    ("Release", "Roblox: out now &middot; Meta Quest: open beta now, full release February 1"),
    *([("Play", f'<a href="{ROBLOX_URL}">Play on Roblox</a> &middot; <a href="{QUEST_BETA_URL}">Join the Quest beta</a>')] if ROBLOX_URL else []),
    ("Website", '<a href="https://lanternhallvr.com/">lanternhallvr.com</a>'),
    ("Contact", f'<a href="mailto:{MAIL}">{MAIL}</a>'),
    ("Follow", f'<a href="{YT}">YouTube</a> &middot; <a href="{TWITCH}">Twitch</a> &middot; <a href="{X_URL}">X</a> &middot; '
               f'<a href="{INSTAGRAM}">Instagram</a> &middot; <a href="{TIKTOK}">TikTok</a> &middot; <a href="{FACEBOOK}">Facebook</a> &middot; <a href="{DISCORD}">Discord</a>'),
]


def press_shot(f, cap, alt, cls=""):
    c = f' class="{cls}"' if cls else ""
    return (f'<figure><a href="{PRESS_DIR}{f}"><img{c} src="{PRESS_DIR}{f}" alt="{html.escape(alt)}" loading="lazy"></a>'
            f'<figcaption>{html.escape(cap)} &middot; <a href="{PRESS_DIR}{f}">Full size</a></figcaption></figure>')


PRESS = head("Press kit: Lanternhall", "Facts, art and screenshots for Lanternhall, the co-op lantern quest game for Meta Quest and Roblox.",
             "press.html", og_image=PRESS_DIR + "lanternhall-vr-emberking-fight.jpg") + f"""
<main class="press">
<div class="press-top">
<h1>Press kit</h1>
<p class="press-hook">Co-op lantern quests: play in VR on Quest, or on Roblox.</p>
<p>Lanternhall is a co-op quest game for up to four friends. Gather your party in Lanternhall, a cozy hall of lanterns, then
step through the gate into Cinderkeep, a lantern-lit castle of puzzles, ash creatures and two great bosses: the First King and
the Emberking. Once the keep is beaten, the Ember Pit's waves keep you coming back for one more run.</p>
</div>
<section>
<h2>Fact sheet</h2>
<dl class="press-facts">{"".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in PRESS_FACTS)}</dl>
</section>
<section>
<h2>Logo and art</h2>
<div class="press-art">
<figure class="card"><a href="{PRESS_DIR}lanternhall-logo.png"><img src="{PRESS_DIR}lanternhall-logo.png" alt="The Lanternhall wordmark" loading="lazy"></a>
<figcaption>Wordmark, transparent PNG &middot; <a href="{PRESS_DIR}lanternhall-logo.png">Download</a></figcaption></figure>
<figure class="card"><a href="assets/icon-512.png"><img class="press-icon" src="assets/icon-512.png" alt="The Lanternhall app icon" loading="lazy"></a>
<figcaption>App icon, 512 &times; 512 PNG &middot; <a href="assets/icon-512.png">Download</a></figcaption></figure>
<figure class="card press-wide"><a href="{PRESS_DIR}lanternhall-key-art.jpg"><img src="{PRESS_DIR}lanternhall-key-art.jpg" alt="Key art: four Lantern Folk adventurers face the Emberking under the Lanternhall wordmark" loading="lazy"></a>
<figcaption>Key art banner &middot; <a href="{PRESS_DIR}lanternhall-key-art.jpg">Download</a></figcaption></figure>
</div>
</section>
<section>
<h2>Screenshots</h2>
<div class="shots">{"".join(press_shot(*s) for s in PRESS_SHOTS)}</div>
<h3>On Roblox</h3>
<div class="shots">{"".join(press_shot(*s) for s in PRESS_ROBLOX_SHOTS)}</div>
</section>
<section>
<h2>Trailer</h2>
<p><a href="{TRAILER}">Watch the Lanternhall trailer on YouTube</a> (90 seconds).</p>
</section>
<section>
<h2>GIFs and clips</h2>
<p class="note">Coming soon. Until then, see <a href="{YT}">our YouTube channel</a>.</p>
</section>
<section>
<h2>Contact</h2>
<p>For press questions or more art, email <a href="mailto:{MAIL}">{MAIL}</a>.</p>
</section>
</main>
""" + FOOT

NOTFOUND = head("Lost in the keep: Lanternhall", "Page not found.", "") + """
<main class="doc" style="text-align:center"><h1>Lost in the keep</h1>
<p class="meta">That page isn't here. Maybe it fell down the Belfry shaft.</p>
<p><a class="btn" href="index.html">Back to Lanternhall</a></p></main>
""" + FOOT

# ---------------------------------------------------------------- guide.html: the Bearer's Guide (G-web-guide.md in the game repo)
# Reads guide/guide.json (schema lanternhall.guide/1, the game's export, copied with its plates into guide/img/ by guide_import.py).
# Every word of guide text comes from that export (the game's docs/specs/G-game-guide-pages.md); nothing is retyped here. A side's
# `web` text replaces its body on the site. A great foe's sealed sides, with his Fells in and Tip, fold into one closed <details>.

GUIDE_JSON = "guide/guide.json"
GUIDE_IMG = "guide/img/"
# The credits block (G-web §6, the game's docs/credits.md). "Voices by Cameron Clanton." is added the day a build ships his recordings.
GUIDE_CREDITS = "Lanternhall is made by Nicholas Scheetz (ShadowStorm)."
FLAME_SVG = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><symbol id="g-flame" viewBox="0 0 16 20">'
             '<path d="M8 1C9 6 14 8.5 14 13.5A6 6 0 0 1 2 13.5C2 10.5 4 8.6 5.2 6.6c.3 2.2 1.1 3.3 2.3 3.5C6.8 7 7 4 8 1z"/></symbol></svg>')
FACT_NAMES = (("fellsIn", "Fells in"), ("where", "Where"), ("tip", "Tip"))
COUNT_NAMES = {"foe": ("foe", "foes"), "boss": ("great foe", "great foes"), "topic": ("topic", "topics")}


def webp_size(path):
    """(width, height) from a .webp header (VP8, VP8L or VP8X); a missing file stops the build."""
    if not os.path.exists(path): raise SystemExit(f"guide: {path} is missing (run python guide_import.py)")
    b = open(path, "rb").read(30)
    kind = b[12:16]
    if kind == b"VP8X": return 1 + int.from_bytes(b[24:27], "little"), 1 + int.from_bytes(b[27:30], "little")
    if kind == b"VP8 ": return int.from_bytes(b[26:28], "little") & 0x3FFF, int.from_bytes(b[28:30], "little") & 0x3FFF
    if kind == b"VP8L":
        bits = int.from_bytes(b[21:25], "little")
        return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    raise SystemExit(f"guide: {path} is not a webp")


def g_img(pid, alt, sizes=None, lazy=True):
    """The big file as src; with `sizes`, the _s file joins it in a srcset."""
    big = f"{GUIDE_IMG}{pid}.webp"
    w, h = webp_size(big)
    srcset = ""
    if sizes:
        small = f"{GUIDE_IMG}{pid}_s.webp"
        srcset = f' srcset="{small} {webp_size(small)[0]}w, {big} {w}w" sizes="{sizes}"'
    return (f'<img src="{big}"{srcset} width="{w}" height="{h}" alt="{html.escape(alt)}"'
            f'{" loading=\"lazy\"" if lazy else ""} decoding="async">')


def g_lines(text):
    """Each line of a side is its own line; an emoji-led line needs no bullet."""
    return "".join(f'<p class="g-l">{html.escape(l.strip())}</p>' for l in text.split("\n") if l.strip())


def g_side(s, tag="h4"):
    return f'<{tag}>{html.escape(s["heading"])}</{tag}>{g_lines(s.get("web") or s["body"])}'


def g_fierce(n):
    flames = "".join(f'<svg class="g-fl{" on" if i < n else ""}" viewBox="0 0 16 20" aria-hidden="true"><use href="#g-flame"/></svg>' for i in range(5))
    return f'<p class="g-fierce" role="img" aria-label="Fierceness {n} of 5">{flames}</p>'


def g_facts(facts, keys):
    rows = "".join(f"<dt>{name}</dt><dd>{html.escape(facts[k])}</dd>" for k, name in FACT_NAMES if k in keys and facts.get(k))
    return f'<dl class="g-facts">{rows}</dl>' if rows else ""


PLATE_SIZES = "(min-width: 900px) 360px, (min-width: 552px) 480px, calc(100vw - 72px)"


def g_head(it):
    return (f'<h3>{html.escape(it["name"])}</h3><p class="g-epi">{html.escape(it.get("epithet", ""))}</p>'
            f'{g_fierce(int(it.get("danger", 0)))}')


def g_foe(it, lazy):
    sides = "".join(g_side(s) for s in it["sections"])
    return (f'<article class="g-card g-foe" id="{it["id"]}"><div class="g-plate">{g_img(it["image"], it["alt"], PLATE_SIZES, lazy)}</div>'
            f'<div class="g-text">{g_head(it)}{g_facts(it.get("facts") or {}, ("fellsIn", "where", "tip"))}{sides}</div></article>')


def g_boss(it, lazy):
    facts = it.get("facts") or {}
    open_sides = "".join(g_side(s) for s in it["sections"] if not s.get("sealed"))
    sealed = [s for s in it["sections"] if s.get("sealed")]
    inset = ""
    if it.get("inset"):
        inset = (f'<figure class="g-inset">{g_img(it["inset"], it["name"] + ", the way through his armour", "(min-width: 600px) 480px, calc(100vw - 104px)")}'
                 f'</figure>')
    if it.get("hintOnly"):
        return (f'<article class="g-card g-boss" id="{it["id"]}"><div class="g-plate">{g_img(it["image"], it["alt"], PLATE_SIZES, lazy)}</div>'
                f'<div class="g-text">{g_head(it)}{g_facts(facts, ("where",))}{open_sides}'
                f'<p class="g-l">🔏 His ways lie sealed in the hall\'s own book. Meet him first.</p></div></article>')
    # the inset sits at the top of the side it heads in the book (His Armour, underImage): every inset shows the way in
    at = next((i for i, s in enumerate(sealed) if s.get("underImage")), 0)
    fold = g_facts(facts, ("fellsIn", "tip")) + "".join((inset if i == at else "") + g_side(s) for i, s in enumerate(sealed))
    return (f'<article class="g-card g-boss" id="{it["id"]}"><div class="g-plate">{g_img(it["image"], it["alt"], PLATE_SIZES, lazy)}</div>'
            f'<div class="g-text">{g_head(it)}{g_facts(facts, ("where",))}{open_sides}</div>'
            f'<details class="g-fold"><summary>⚠ Spoilers: how to fell it</summary>{fold}</details></article>')


def g_topic(it):
    cap = next((s for s in it["sections"] if s["heading"] == "Caption"), None)
    rest = [s for s in it["sections"] if s is not cap]
    figcap = f"<figcaption>{g_lines(cap.get('web') or cap['body'])}</figcaption>" if cap else ""
    fig = f'<figure class="g-vig">{g_img(it["image"], it["alt"], "(min-width: 900px) 440px, calc(100vw - 72px)")}{figcap}</figure>'
    sides = "".join(g_side(s, "h3" if i == 0 else "h4") for i, s in enumerate(rest))
    return f'<article class="g-card g-topic" id="{it["id"]}">{fig}{sides}</article>'


def g_note(it):
    return '<div class="g-note">' + "".join(f'<p class="g-nh">{html.escape(s["heading"])}</p>{g_lines(s.get("web") or s["body"])}'
                                            for s in it["sections"]) + "</div>"


def g_tail(pid):
    return f'<div class="g-tail">{g_img(pid, "")}</div>' if pid else ""


def g_book(book, state):
    out = [f'<section class="g-book" id="book-{book["id"]}"><h2>{html.escape(book["emoji"])} {html.escape(book["title"])}</h2>'
           f'<p class="g-line">{html.escape(book["line"])}</p>']
    cards, tail = [], ""
    two = " g-two" if all(i["kind"] in ("page", "topic") for i in book["items"]) else ""

    def flush():
        if cards: out.append(f'<div class="g-cards{two}">{"".join(cards)}</div>')
        if tail: out.append(g_tail(tail))
        cards.clear()

    for it in book["items"]:
        k = it["kind"]
        if k == "page":
            out.append(g_note(it))
        elif k == "world":
            flush()
            c = it.get("colour", "#E8662A").lstrip("#")
            r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
            out.append(f'<div class="g-world" id="{book["id"]}-{it["id"]}" style="background:rgba({r},{g},{b},.18);border-color:#{c}">'
                       f'<h3>{html.escape(it["emoji"])} {html.escape(it["name"])}</h3><p>{html.escape(it.get("line", ""))}</p></div>')
            tail = it.get("tailpiece", "")
        elif k in ("foe", "boss"):
            cards.append((g_foe if k == "foe" else g_boss)(it, lazy=state["lazy"]))
            state["lazy"] = True
        elif k == "topic":
            cards.append(g_topic(it))
    flush()
    out.append('<p class="g-up"><a href="#contents">↑ Contents</a></p></section>')
    return "".join(out)


def build_guide():
    guide = json.load(open(GUIDE_JSON, encoding="utf-8"))
    if guide.get("schema") != "lanternhall.guide/1": raise SystemExit(f"{GUIDE_JSON}: unknown schema {guide.get('schema')!r}")
    books = sorted(guide["books"], key=lambda b: b.get("order", 0))
    ids = ["contents"] + [f"book-{b['id']}" for b in books]
    for b in books:
        for it in b["items"]:
            if it["kind"] == "world": ids.append(f"{b['id']}-{it['id']}")
            elif it["kind"] != "page":
                ids.append(it["id"])
                if not it.get("alt", "").strip(): raise SystemExit(f"guide: {it['id']} has no Alt: text")
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup: raise SystemExit(f"guide: duplicate anchors {dup}")
    contents = []
    for b in books:
        n = {}
        for it in b["items"]:
            if it["kind"] in COUNT_NAMES: n[it["kind"]] = n.get(it["kind"], 0) + 1
        count = " &middot; ".join(f"{v} {COUNT_NAMES[k][v != 1]}" for k, v in n.items())
        contents.append(f'<a class="g-bookcard" href="#book-{b["id"]}"><span class="g-be" aria-hidden="true">{html.escape(b["emoji"])}</span>'
                        f'<b>{html.escape(b["title"])}</b><span class="g-bl">{html.escape(b["line"])}</span><span class="g-bn">{count}</span></a>')
    bar = ('<nav class="g-bar" aria-label="Books">' + '<span aria-hidden="true">&middot;</span>'.join(
        f'<a href="#book-{b["id"]}">{html.escape(b["emoji"])} {html.escape(b.get("plaque", b["title"]).split(" · ")[-1])}</a>' for b in books) + "</nav>")
    intro = guide.get("intro", "")
    desc = html.escape(re.sub(r"^\W+", "", intro))   # the intro without its leading emoji
    state = {"lazy": False}   # the first foe's plate loads at once; every other picture is lazy
    body = "".join(g_book(b, state) for b in books)
    return (head("The Bearer's Guide · Lanternhall", desc, "guide.html", og_image="guide/img/og_guide.jpg", bar=bar) +
            f'<main class="guide">{FLAME_SVG}<div class="g-top" id="contents"><h1>The Bearer\'s Guide</h1>'
            f'<p class="g-intro">{html.escape(intro)}</p><nav class="g-books" aria-label="Contents">{"".join(contents)}</nav></div>'
            f'{body}<aside class="g-credits"><p>{html.escape(GUIDE_CREDITS)}</p></aside></main>\n' + FOOT)

# ---------------------------------------------------------------- tidings: notice.json (Round T §7)

NOTICE_SRC = "notice-src.json"
CHANNELS = ("Beta", "Alpha")
NOTICE_PLACES = ("Beta", "Alpha", "Roblox")
ID_RE = re.compile(r"^[a-z0-9-]{1,32}$")
ISO_RE = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")


def glyphs(s):
    """Length the way the game counts it: an emoji (with its variation selector) is one."""
    return len([c for c in s if c not in "\ufe0f\u200d"])


def derive_latest(releases):
    """The newest build per channel from releases/*.md: `code:` is the build of the release's `channel`, `alpha_code:` the
    Alpha flavour of the same version (Round T §8: 0.19.0 = 1900 Beta / 1901 Alpha)."""
    latest = {}
    for r in releases:
        cands = []
        chan = r.get("channel", "Alpha")
        if r.get("code", "").isdigit() and chan in CHANNELS: cands.append((chan, int(r["code"])))
        if r.get("alpha_code", "").isdigit(): cands.append(("Alpha", int(r["alpha_code"])))
        for c, code in cands:
            if c not in latest or code > latest[c]["code"]:
                latest[c] = {"version": r["version"], "code": code}
    return latest


def build_notice():
    src = {"schema": 1, "notices": []}
    if os.path.exists(NOTICE_SRC):
        src = json.load(open(NOTICE_SRC, encoding="utf-8"))
    latest = derive_latest(RELEASES)
    for chan, o in (src.get("latest") or {}).items():   # a manual override can only RAISE the release-derived value
        if chan in CHANNELS and isinstance(o, dict) and str(o.get("code", "")).isdigit():
            if chan not in latest or int(o["code"]) > latest[chan]["code"]:
                latest[chan] = {"version": str(o.get("version", "")), "code": int(o["code"])}
    notices = src.get("notices") or []
    if len(notices) > 3: raise SystemExit("notice-src.json: at most 3 notices")
    out = []
    for n in notices:
        nid = n.get("id", "")
        if not ID_RE.match(nid): raise SystemExit(f"notice id {nid!r}: must be [a-z0-9-], 1-32 characters")
        title = n.get("title") or "Hear ye!"
        text = n.get("text", "")
        if not 1 <= glyphs(title) <= 24: raise SystemExit(f"notice {nid}: title 1-24 characters")
        if glyphs(text) > 160 or text.count("\n") > 3: raise SystemExit(f"notice {nid}: text at most 160 characters and 3 line breaks")
        for k in ("from", "until"):
            if n.get(k) and not ISO_RE.match(n[k]): raise SystemExit(f"notice {nid}: {k} must be UTC ISO-8601 (2026-11-24T00:00:00Z)")
        e = {"id": nid, "title": title, "text": text}
        for k in ("from", "until"):
            if n.get(k): e[k] = n[k]
        e["wrist"] = "never" if n.get("wrist") == "never" else "once"
        # Notice places (bible §4.10, decisions 2026-11-25): Beta, Alpha, Roblox; no list = all three. Quest builds before 0.20.0 read
        # a list naming only Roblox as both flavours, so the notice app holds Roblox-only notices until 0.20.0 is the latest release.
        ch = [c for c in (n.get("channels") or list(NOTICE_PLACES)) if c in NOTICE_PLACES]
        e["channels"] = ch or list(NOTICE_PLACES)
        out.append(e)
    # `updated` is stamped by Tools/release/notice.ps1 in notice-src.json; else the newest release date (stable between builds)
    updated = src.get("updated") or ((RELEASES[0].get("date", "2026-01-01") + "T00:00:00Z") if RELEASES else "2026-01-01T00:00:00Z")
    doc = {"schema": 1, "updated": updated, "latest": {c: latest[c] for c in CHANNELS if c in latest}, "notices": out}
    data = json.dumps(doc, ensure_ascii=False, indent=1) + "\n"
    if len(data.encode("utf-8")) > 8192: raise SystemExit("notice.json is over 8 KB: the game would ignore it")
    open("notice.json", "w", encoding="utf-8", newline="\n").write(data)


# ---------------------------------------------------------------- report.html (Round T §5): static, no network requests at all

REPORT = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="no-referrer">
<link rel="icon" href="data:,">
<title>Send a player report: Lanternhall</title>
<style>
:root{--bg:#17110c;--panel:#241a12;--ink:#f3e6cf;--dim:#bfae93;--gold:#f2c25c;--line:#4a3726}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:720px;margin:0 auto;padding:24px 16px 48px}
h1{color:var(--gold);font-size:1.6rem;margin:0 0 4px}
.meta{color:var(--dim);margin:0 0 20px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:16px;margin:0 0 16px;overflow-wrap:anywhere}
table{border-collapse:collapse;width:100%}
th{color:var(--dim);font-weight:600;text-align:left;vertical-align:top;padding:4px 12px 4px 0;white-space:nowrap}
td{padding:4px 0}
.btns{display:flex;flex-wrap:wrap;gap:10px;margin:8px 0 16px}
button,a.btn{background:var(--gold);color:#1b130c;border:0;border-radius:8px;padding:10px 16px;font:600 1rem system-ui,sans-serif;text-decoration:none;cursor:pointer}
a.btn.ghost{background:transparent;color:var(--gold);border:1px solid var(--gold)}
pre{white-space:pre-wrap;margin:0;color:var(--dim);font-size:.85rem}
.warn{color:#ffb4a0}
</style></head><body><main>
<h1>Send a player report</h1>
<p class="meta">This page reads the report from the link itself, here in your browser. Nothing on this page is sent anywhere until you choose to.</p>
<div id="none" class="card" hidden><p class="warn">No report found in this link.</p>
<p>Open it from the game: Settings Book &rsaquo; Safety &rsaquo; Thy reports &rsaquo; the report &rsaquo; Send.</p></div>
<div id="has" hidden>
<div class="card"><table id="tbl"></table></div>
<div class="btns"><button id="copy" type="button">Copy the report</button><a id="mail" class="btn ghost" href="#">Email it to MAILADDR</a></div>
<p id="copied" class="meta" hidden>Copied.</p>
<p>Or send it to a moderator as a Discord direct message. Never post reports in public channels.</p>
<div class="card"><pre id="raw"></pre></div>
</div>
<script>
(function(){
  var MAIL="MAILADDR";
  function b64url(s){s=s.replace(/-/g,"+").replace(/_/g,"/");while(s.length%4)s+="=";var bin=atob(s),bytes=new Uint8Array(bin.length);
    for(var i=0;i<bin.length;i++)bytes[i]=bin.charCodeAt(i);return new TextDecoder("utf-8").decode(bytes);}
  var h=location.hash.replace(/^#/,""),rec=null;
  if(h.indexOf("r1.")===0){try{rec=JSON.parse(b64url(h.substring(3)));}catch(e){rec=null;}}
  if(!rec||typeof rec!=="object"){document.getElementById("none").hidden=false;return;}
  var WHY={1:"Hurtful words or voice",2:"Spoiling the play",3:"Unfit name or look",4:"Something else"};
  var who=rec.who||{},by=rec.by||{};
  var rows=[["Report",rec.c],["When (UTC)",rec.t],["Build",rec.b],["Why",WHY[rec.why]||rec.why],["Where",[rec.where,rec.scene,rec.area].filter(Boolean).join(" \u00b7 ")],
    ["Hall code",rec.hall],["Session",rec.sid],["Bearers present",rec.n],
    ["Reported",[who.name,who.raw&&who.raw!==who.name?"(typed: "+who.raw+")":"",who.tag?"tag "+who.tag:""].filter(Boolean).join(" ")],["Reported id",who.id],
    ["By",[by.name,by.tag?"tag "+by.tag:""].filter(Boolean).join(" ")],["By id",by.id]];
  var shown=rows.filter(function(r){return r[1]!==undefined&&r[1]!==null&&r[1]!=="";});
  var tbl=document.getElementById("tbl");
  shown.forEach(function(r){var tr=document.createElement("tr"),th=document.createElement("th"),td=document.createElement("td");
    th.textContent=r[0];td.textContent=String(r[1]);tr.appendChild(th);tr.appendChild(td);tbl.appendChild(tr);});
  var text="Lanternhall player report\n\n"+shown.map(function(r){return r[0]+": "+r[1];}).join("\n")+"\n\n(raw) "+JSON.stringify(rec);
  document.getElementById("raw").textContent=JSON.stringify(rec,null,1);
  var code=rec.c||"LH-??????";
  document.getElementById("mail").href="mailto:"+MAIL+"?subject="+encodeURIComponent("Player report "+code)+"&body="+encodeURIComponent(text+"\n\nAnything to add:\n");
  document.getElementById("copy").onclick=function(){
    function done(){document.getElementById("copied").hidden=false;}
    function fallback(){var ta=document.createElement("textarea");ta.value=text;document.body.appendChild(ta);ta.select();try{document.execCommand("copy");done();}catch(e){}document.body.removeChild(ta);}
    if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(text).then(done,fallback);}else fallback();
  };
  document.getElementById("has").hidden=false;
})();
</script>
</main></body></html>
""".replace("MAILADDR", MAIL)

build_notice()
for name, body in [("index.html", INDEX), ("guide.html", build_guide()), ("updates.html", UPDATES), ("support.html", SUPPORT),
                   ("privacy.html", PRIVACY), ("terms.html", TERMS), ("404.html", NOTFOUND), ("report.html", REPORT),
                   ("press.html", PRESS)]:
    open(name, "w", encoding="utf-8", newline="\n").write(body)
open("CNAME", "w", newline="\n").write("lanternhallvr.com\n")
open(".nojekyll", "w").write("")
open("README.md", "w", encoding="utf-8", newline="\n").write("# lanternhallvr.com\n\nStatic site for Lanternhall, served by GitHub Pages. "
                             "Edit `build.py` and run `python3 build.py` to regenerate the pages.\n\n"
                             "Tidings: `notice-src.json` (edited by `Tools/release/notice.ps1` in the game repo) becomes `notice.json`, which the game "
                             "reads; its `latest` block comes from the releases' `code:` / `alpha_code:` front matter (the newest per channel; "
                             "`notice-src.json` may only raise it). `report.html` decodes a player report from its link fragment, offline.\n\n"
                             "The Bearer's Guide: `guide.html` is built from `guide/guide.json` and `guide/img/`, which `python guide_import.py` "
                             "copies from the game repo (its guide export and web plates); rerun it, then build.py, when the guide changes.\n\n"
                             "Roblox: the Updates page's Roblox tab reads `roblox/releases.json`, which `python roblox_import.py` makes from the "
                             "Roblox repo's `docs/releases.json` (versions and dates) and the player-facing notes in `roblox/notes.json`. It lives "
                             "outside `releases/` so the Discord Action and `notice.json` never see it. `ROBLOX_URL` in build.py stays None "
                             "until the Roblox place is public.\n")
print("ok")
