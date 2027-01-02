"""Writes the Hogwarts Saga wiki pages (docs/saga/*.md) from the modules' docs-data.json files.
Usage: python tools/build_saga_docs.py   Then: python tools/build_guidebook.py saga
Pages without data (getting-started, install-and-server, troubleshooting) are written by hand."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "saga"
D = lambda m: json.loads((ROOT / f"modules/{m}/docs-data.json").read_text(encoding="utf8"))
J = lambda n: json.loads((ROOT / f"design/{n}.json").read_text(encoding="utf8"))
magic, guide, story, mastery, bosses, creatures, castle, grounds, forest, core, score = map(D, "magic guide story mastery bosses creatures castle grounds forest core score".split())
items = J("items")

STAGE = {s["id"]: (c["number"], s["title"]) for c in guide["chapters"] for s in c["stages"]}
QUEST = {q["id"]: q["title"] for q in guide["side_quests"]}
NAMES = {"kitchen_pear": "The kitchen pear", "trophy_room": "The trophy room", "prefects_bath": "The prefects' bath", "vanishing_cabinet": "The vanishing cabinet", "one_eyed_witch": "The one-eyed witch", "fourth_mirror": "The fourth mirror", "gregory": "Gregory's statue", "fluffy_corridor": "Fluffy's corridor", "snape_cupboard": "Snape's cupboard", "half_blood_page": "The Half-Blood page", "giant_chess": "Giant chess", "mirror_room": "The mirror room", "moody_trunk": "Moody's trunk", "headmaster_shelf": "The headmaster's shelf", "owl_nest": "The owl's nest", "clock_face": "The clock face", "statue_alive": "The living statue", "hourglass_room": "The hourglass room", "restricted_section": "The Restricted Section", "star_dome": "The star dome", "lake_grotto": "The lake grotto", "boathouse_boat": "The broken boat", "hagrid_garden": "Hagrid's garden", "pitch_locker": "The shut locker", "shack_wallpaper": "The shack's wallpaper", "hogs_head_portrait": "The Hog's Head portrait", "honeydukes_cellar": "The Honeydukes cellar", "graveyard_crypt": "The graveyard crypt", "station_platform": "The fourth pillar", "dragon_eggshell": "The dragon's eggshell", "flying_car": "The flying car", "centaur_circle": "The centaur circle", "unicorn_glade": "The unicorn glade", "thestral_clearing": "The thestral clearing", "bowtruckle_tree": "The bowtruckle tree", "webbed_hollow": "The webbed hollow", "still_pool": "The still pool", "hermit_camp": "The hermit's camp", "giant_nest": "The giant's nest", "hollow_oak": "The hollow oak"}
SECRET = {s["id"]: NAMES[s["id"]] for s in magic["secrets"]}
ITEM = {i["id"]: i["name"] for i in items} | {i["id"]: i["name"] for i in magic["items"]}
SPELL = {s["id"]: s["name"] for s in magic["spells"]}
SUBJ = {s["id"]: s["name"] for s in mastery["subjects"]}
RANK = ["Novice", "Student", "Adept", "Expert", "Master"]
NICE = {"quest": "side quest", "chapter_4 bundle": "chapter 4", "secret ": "secret: "}

def say(t):
    """Turns ids inside a text into the names players see."""
    t = str(t)
    t = re.sub(r"\b(c\d_\w+)", lambda m: f"story, chapter {STAGE[m[1]][0]}: *{STAGE[m[1]][1]}*" if m[1] in STAGE else m[1], t)
    t = t.replace("story, story, ", "story, ")
    t = re.sub(r"\b(until|after|up to|in) story, chapter (\d): ", lambda m: f"{m[1]} the chapter {m[2]} step ", t, flags=re.I)
    t = re.sub(r"\b(?:side )?quest (\w+)", lambda m: f"side quest *{QUEST[m[1]]}*" if m[1] in QUEST else m[0], t)
    t = t.replace("FH wand", "wand")
    t = re.sub(r"\bcraft(?: \d)?(?=$|;)", "crafting table", t, flags=re.I)
    t = re.sub(r"\b(Creatures|Herbology|Astronomy) (?:rank )?(\d)\b(?!\))", lambda m: f"{m[1]}, {RANK[int(m[2])]}", t)
    t = re.sub(r"\bhidden_page\b", "*Notes in the Margin*", t)
    t = re.sub(r"\bsecret:? (\w+_\w+)", lambda m: "secret: " + SECRET.get(m[1], m[1].replace("_", " ")), t)
    t = re.sub(r"\((Charms|Defence|Duelling|Potions|Herbology|Astronomy|Transfiguration|Creatures) (\d)\)", lambda m: f"({m[1]} {RANK[int(m[2])]})", t)
    t = re.sub(r"look:(\w+)", lambda m: LOOK.get(m[1], m[1].replace("_", " ")), t)
    t = re.sub(r"spell:(\w+)", lambda m: SPELL.get(m[1], m[1]), t)
    t = re.sub(r"item:hogwarts_saga:(\w+)", lambda m: ITEM.get(m[1], m[1]), t)
    t = re.sub(r"knuts\*(\d+)", lambda m: f"{int(m[1]) // 493} Galleons", t)
    t = re.sub(r"\b(\w+_\w+)\b", lambda m: ITEM.get(m[1]) or SPELL.get(m[1]) or m[1].replace("_", " "), t)
    return re.sub(r"\*(\d+)(?=$|[,; ])", r" x\1", t).replace("|", "/").replace("\n", " ").strip()

LOOK = {l["id"]: l["name"] + " (a look)" for l in magic["looks"]}
cap = lambda s: s[:1].upper() + s[1:]
def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(c).replace("|", "/").replace("\n", " ") or "-" for c in r) + " |" for r in rows]) + "\n"
def write(name, text):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.md").write_text(text.strip() + "\n", encoding="utf8", newline="\n")
img = lambda f, alt: f"![{alt}](images/{f}.jpg)\n"

# ---------- progression
t = [f"""# Progression guide

The story has seven chapters and an evening after them, {len(STAGE)} steps in all. You never have to follow it: see [free roam](#free-roam). Everything you learn off the story still counts when you come back to it.

The line at the top left always shows your next step, and every step has its own advancement.

{img("bridge-and-gate", "The bridge and the gate at dusk")}
## A good order for a new player

1. **Sign the letter** and get your wand at Ollivander's.
2. **Be sorted**, then take **Charms lesson 1** for Lumos and Wingardium Leviosa.
3. **Charms lesson 2** gives Depulso and Alohomora, which opens locked places.
4. Take the first **Defence** lesson. Protego and Expelliarmus carry you through most fights.
5. Visit **Barnaby's Scrolls** in Hogsmeade when you have some Galleons. Incendio (7 G) and Aguamenti (6 G) are good first buys.
6. Meet **Madam Hooch** at the pitch, then buy a broom from Mirabel.
7. Bring one subject to **Adept** before chapter 5. The club lesson there asks for it.
8. Learn the **Patronus** before you go near the lake in chapter 3. Nothing else works on dementors.

## Free roam

Choose *Explore freely* when asked, or later in the menu (**H**). Every place, class and teacher is open, side quests work, and you can join the story whenever you like.

## The story, step by step

Steps marked *(spoiler)* give away a turn of the story, so their task is left out here. The times are estimates.
"""]
for c in guide["chapters"]:
    mins = sum(s["minutes"] for s in c["stages"])
    t.append(f"\n### Chapter {c['number']}: {c['title']}" + (f"\n\nAbout {round(mins)} minutes.\n" if mins else "\n"))
    t.append(table(["Step", "What to do"], [[f"**{s['title']}**", "*(spoiler)* Follow the line on your screen" if s["spoiler"] else s["objective"]] for s in c["stages"]]))
write("progression", "\n".join(t))

# ---------- spells
FIX = {"ascendio": "11 blocks up / steer while rising / takes a friend", "carpe_retractum": "20 blocks / 24 blocks / lets you swing", "apparate": "32 blocks / ready again in 15 s / takes a friend",
 "reducto": "8 damage / pierces 2 / breaks boss armour marks", "bombarda": "6 damage / 7 damage / two charges", "episkey": "6 health / also stops bleeding / 8 health", "vulnera_sanentur": "works in 5 s / you may walk / 18 health",
 "scourgify": "4 blocks / 5 blocks / also repairs gear by 2%", "patronus": "6 s, radius 8 / circles you first / radius 10, heals friends", "geminio": "lasts 8 s / bursts for 3 damage / two copies", "duro": "lasts 8 s / 4x3 blocks / can be pushed (Shaper path)",
 "engorgio": "12 s / 1.8 times the size / +2 hearts", "protego_maxima": "14 s / 6 blocks / foes slowed at the edge", "herbivicus": "two growth stages / 5x5 blocks / also heals friends standing there"}
def learn(s):
    first = [x for x in s["learn"] if not (x.startswith("scroll,") and any("Barnaby" in y for y in s["learn"]))]
    return cap(say("; ".join(first)).replace("Barnaby ", "Barnaby's Scrolls, ").replace("lesson 1 Exceeds", "lesson 1 with *Exceeds Expectations*").replace("lesson 2 Exceeds", "lesson 2 with *Exceeds Expectations*").replace("lesson 1 Outstanding", "lesson 1 with *Outstanding*"))
t = [f"""# Spells

All {len(magic['spells'])} spells of Hogwarts Saga. Hold **Z** for the spell book, tap **V** for the next spell, hold **V** and press 1 to 4 to cast directly, and press **N** for the next set.

Ranks in the matching [class](classes.md) make a spell stronger: the last column shows what **Adept / Expert / Master** add. Every spell also recovers faster and hits harder with each rank. Prices: G = Galleon, S = Sickle. A Galleon is 17 Sickles.

Shops ask for a rank before they sell some spells. Once learnt, a spell stays yours.
"""]
order = [s["id"] for s in mastery["subjects"]] + ["none"]
for sub in order:
    L = [s for s in magic["spells"] if s["subject"] == sub]
    if not L: continue
    t.append(f"\n## {SUBJ.get(sub, 'Forbidden curses')}\n")
    if sub == "none": t.append("These never improve. Using them has a price, and three of them are hidden.\n")
    t.append(table(["Spell", "What it does", "Wait", "How to learn it", "Adept / Expert / Master"], [[f"**{s['name']}**", s["about"], s["cooldown_s"] + " s", learn(s), cap(say(FIX.get(s["id"], s["better_with_rank"])))] for s in L]))
COMBO = {("wingardium_leviosa", "confringo"): "", ("lumos", "patronus"): "doubles the reach of the Patronus"}
t.append("\n## Combinations\n\nCast the second spell soon after the first for an extra effect. The spell book lists them too.\n\n" + "\n".join(f"- **{SPELL[c['first']]}**, then **{SPELL[c['then']]}**" + (f": {COMBO[k]}" if COMBO.get(k := (c['first'], c['then'])) else "") for c in magic["combinations"]))
t.append("\n\nWith *Harry Potter: Wizarding World* installed you also have its own wand and spell wheel. Those spells are on the [1.21.11 spell page](../spells.md).")
write("spells", "\n".join(t))

# ---------- classes
xp = mastery["xp"]["needed_for_rank"]; f = mastery["factors_by_rank"]
t = [f"""# Classes and mastery

Nine subjects, each with lessons, exams and five ranks. Talk to a teacher to begin. If the teacher is busy, the enchanted quill in the room holds the lesson. **H**, then **Skills**, shows everything and leads you to the right room.

{img("greenhouse", "The greenhouse, where Herbology is taught")}
## Ranks

{table(["Rank"] + RANK, [["Points needed"] + [xp[r.lower()] for r in RANK], ["Spell waiting time"] + [f"{round(x * 100)}%" for x in f["cooldown"]], ["Spell power"] + [f"{round(x * 100)}%" for x in f["power"]]])}
- The first three lessons give {', '.join(map(str, mastery['xp']['lesson_1_2_3'][:2]))} and {mastery['xp']['lesson_1_2_3'][2]} points. From lesson 2 on, *Exceeds Expectations* adds {mastery['xp']['bonus_by_grade_from_lesson_2']['Exceeds Expectations']} and *Outstanding* adds {mastery['xp']['bonus_by_grade_from_lesson_2']['Outstanding']}.
- Each **field note** gives {mastery['xp']['field_note']} points. They are small tasks outside the classroom, listed below.
- You lose nothing when you fail. Exams unlock Adept, Expert and Master.
- At Expert you choose one of two **paths**. It grows again at Master.
- You can become Master in {mastery['xp']['masteries_before_the_story_ends']} subjects before the story ends, and in all of them afterwards.
"""]
for s in mastery["subjects"]:
    t.append(f"\n## {s['name']}\n\nTeacher: **{' or '.join(s['teachers'])}**\n")
    t.append(table(["Rank", "What you get"], [[cap(r), x] for r, x in s["ranks"].items()]))
    t.append("\n**Paths**\n\n" + "\n".join(f"- **{p['name']}**: {p['expert'][:1].lower() + p['expert'][1:] if not p['expert'].startswith(('Wing', 'Repa', 'Prot', 'Spro', 'Repar')) else p['expert']}. At Master: {p['master']}." for p in s["paths"]))
    t.append("\n**Field notes:** " + "; ".join(n["text"][:1].lower() + n["text"][1:] for n in s["field_notes"]) + ".\n")
write("classes", "\n".join(t))

# ---------- items, shops, recipes, potions
def nice_id(i):
    i = i.lstrip("#"); tag = i.split(":")[1]
    return {"planks": "any planks", "wool": "any wool"}.get(tag, ITEM.get(tag, tag.replace("_", " ").title()))
def recipe_rows():
    for r in guide["recipes"]:
        n = r["result"].get("count", 1); name = ITEM.get(r["result"]["id"].split(":")[1], r["id"].replace("_", " ").title())
        if "pattern" in r:
            grid = "<br>".join(" ".join(f"`{c if c != ' ' else '-'}`" for c in row) for row in r["pattern"])
            yield [f"**{name}**" + (f" x{n}" if n > 1 else ""), grid, ", ".join(f"`{k}` {nice_id(v if isinstance(v, str) else v[0])}" for k, v in r["key"].items())]
        else:
            ing = r.get("ingredients", []); yield [f"**{name}**" + (f" x{n}" if n > 1 else ""), "any order", ", ".join(nice_id(v if isinstance(v, str) else v[0]) for v in ing)]
def ware(g):
    n = SPELL.get(g.get("spell")) or ITEM.get(g.get("item")) or (g.get("broom") or g.get("item")).replace("_", " ").title()
    return f"{n} {g['price']}" + (f" (needs {SUBJ[g['subject']]} {RANK[g['rank']]})" if g.get("rank") else "") + (f", {g['per_day']} a day" if g.get("per_day") else "")
STIR = {"H": "with the clock", "A": "against the clock"}
t = [f"""# Items, shops and recipes

1 Galleon (G) = 17 Sickles (S) = 493 Knuts. You earn money in the story, in side quests and from creatures.

## Shops in Hogsmeade
"""]
for s in magic["shops"]:
    if s["goods"]: t.append(f"\n**{s['name']}**: " + "; ".join(map(ware, s["goods"])) + ".\n")
t.append("\n**Gringotts** exchanges and keeps your money.\n")
t.append("\n## Crafting recipes\n\nA dash is an empty slot.\n\n" + table(["Item", "Grid", "Ingredients"], recipe_rows()))
t.append("\n## Potions\n\nUse a cauldron. The stirring order matters: H = with the clock, A = against it. The Four Houses adds its own potions, which its guide book lists.\n\n" + table(["Potion", "Potions rank", "Ingredients", "Stir"],
  [[f"**{p['name']}**", RANK[p["potions_rank"]], ", ".join(re.sub(r"(\d+) (\w+)", lambda m: f"{m[1]} {m[2].replace('_', ' ')}", x) for x in p["ingredients"]), " ".join(p["stir"])] for p in magic["potions"]]))
use = {"The Marauder's Map": "shows the castle, its people and its hidden ways", "Pensieve": "block: watch scenes you have seen again", "Old Boot": "hold for 2 seconds: travel to Hogwarts or back"}
get = {i["name"]: i["get"] for i in magic["items"]}
t.append("\n## All items\n\n" + table(["Item", "Where it comes from", "What it does"], [[f"**{i['name']}**", cap(say("; ".join(get[i["name"]]) if i["name"] in get else i["source"])), cap(say(use.get(i["name"], i["use"])))] for i in items if i["id"] != "golden_egg" or True]))
write("items", "\n".join(t))

# ---------- brooms
q = magic["quidditch"]; fl = mastery["factors_by_rank"]
t = f"""# Brooms and Quidditch

{img("quidditch-pitch", "The Quidditch pitch")}
## Flying

Press **B** to mount your broom. It goes where you look, so you can dive, climb and bank. **W** and **S** change speed, **Space** climbs, **Ctrl** boosts and **sneak** gets off. Diving builds speed, and you can turn that speed into height again.

## Buying a broom

Mirabel's Brooms in Hogsmeade sells them:

{table(["Broom", "Price"], [[f"**{g['broom'].replace('_', ' ').title()}**", g["price"]] for s in magic["shops"] if s["id"] == "mirabel" for g in s["goods"] if "broom" in g])}
A Broom Servicing Kit (1 G, or crafted) makes the boost last 10% longer for 10 minutes.

## Getting better

Madam Hooch teaches Flying at the pitch. Your rank changes the broom:

{table(["Rank"] + RANK, [["Top speed"] + [f"{round(x * 100)}%" for x in fl["broom_speed"]], ["Turning"] + [f"{round(x * 100)}%" for x in fl["broom_turning"]]])}
Adept adds a second boost, and Expert adds a barrel roll with **Left Alt**.

## Quidditch

- Start a match at the pitch, or anywhere on it with a Quidditch Crate.
- A full match lasts {int(q['full_match_s'] // 60)} minutes, a short one {int(q['short_match_s'] // 60)}.
- A goal is worth {int(q['goal'])} points.
- The Snitch appears after {int(q['snitch_after_s'])} seconds. Stay close to it for {q['snitch_hold_s']} seconds to catch it, for {int(q['snitch'])} points.
- The big board at the pitch shows the score.
"""
write("brooms-and-quidditch", t)

# ---------- creatures
DANGER = ["Harmless", "Low", "Careful", "Dangerous", "Very dangerous", "Run"]
t = f"""# Creatures

{len(creatures['entities'])} creatures and beings are made for Hogwarts Saga. The Four Houses adds more, such as hippogriffs, nifflers, acromantulas, trolls and dementors.

{img("unicorn", "A unicorn")}
{table(["Creature", "Where", "Health", "Danger", "What works"], [[f"**{c['name']}**", c["where"], c["health"] if not c["immortal"] else "cannot die", DANGER[c["danger"]], c["approach"] if c["approach"] not in ("None", "-") else "Nothing needed"] for c in creatures["entities"]])}
## Good to know

""" + "\n".join(f"- **{c['name']}**: {c['text']}" for c in creatures["entities"]) + "\n\n## Ghosts\n\n" + ", ".join(g["name"] for g in creatures["ghosts"]) + " drift through the castle and talk to you.\n\n## Mounts\n\nHippogriffs and thestrals carry you once they trust you. The Silver Whistle (Creatures, Adept) calls one under the open sky.\n"
write("creatures", t)

# ---------- bosses
t = f"""# Bosses

Spoilers: this page says who you fight and how to win.

Every fight can be won alone or with friends. With two players a boss has {bosses['rules']['health_for_two']} times the health. Friends can raise you in {int(bosses['rules']['raise_seconds'])} seconds, and you carry {bosses['rules']['bottles']} healing bottles.

**Read the signs:** white means step aside, blue means ward (sneak and right-click), gold means the boss is open, so strike. Dots and arrows show where to go.

"""
WHEN = {"troll": "c1_troll", "basilisk": "c2_basilisk", "dementors": "c3_lake", "dragon": "c4_dragon", "voldemort_return": "c4_graveyard", "nagini": "c6_nagini", "voldemort_final": "c7_final"}
for b in bosses["bosses"]:
    hp = f"{int(b['health']['one'])} alone, {int(b['health']['two'])} for two" if b["health"] else "cannot be killed in this fight"
    t += f"## {b['name']}" + (" (chapter 4)" if b["id"] == "voldemort_return" else " (the end)" if b["id"] == "voldemort_final" else "") + f"\n\n- **Where:** {b['where']}, chapter {STAGE[WHEN[b['id']]][0]}\n- **Health:** {hp}\n- **How to win:** {b['how']}\n- **Attacks (damage):** {', '.join(b['moves'])}\n\n"
t += "## Rematches\n\nAfter the ending you can fight bosses again, with options such as faster warnings, mixed moves or basic bolts only.\n"
write("bosses", t)

# ---------- places
def pos(p): return f"{p[0]}, {p[1]}, {p[2]}"
t = f"""# Places

Hogwarts is a world of its own, so your other worlds do not change. `/hogwarts` takes you there and back. Open the map with **H** to travel to places you know. Coordinates are x, y, z: press F3 to see yours.

{img("castle-from-the-air", "The castle from the air")}
## In the castle

{table(["Place", "Coordinates"], [[l["name"], pos(l["pos"])] for l in castle["locations"]])}
{img("library", "The library")}
**Doors with a will of their own**

""" + "\n".join(f"- **{k.title()}**: {v['how']}" for k, v in castle["doors"].items()) + "\n" + "\n".join(f"- **{k.replace('_', ' ').capitalize()}**: {v}" for k, v in castle["moving"].items() if k != "room_of_requirement") + f"""
- **Room of Requirement**: walk past the blank wall on the seventh floor three times, from one side to the other.

{img("room-of-requirement", "The Room of Requirement, open")}
## Outside

{table(["Place", "Coordinates"], [[l["name"], pos(l["pos"])] for l in grounds["locations"] if not l.get("secret")])}
## Hogsmeade

{table(["Building", "Coordinates", "About"], [[s["name"], pos(s["pos"]), s.get("text", "").replace("Four Houses shop", "Shop").replace("Four Houses bank", "Bank")] for s in grounds["shops"]])}
## Forbidden Forest

{img("forest-moonlight", "Moonlight in the Forbidden Forest")}
Pale mushrooms mark the safe path.

{table(["Place", "Coordinates"], [[l["name"], pos(l["pos"])] for l in forest["locations"] if not l["id"].startswith("secret")])}
The forest also hides places that are not on this list. See [secrets](secrets.md).
"""
write("places", t)

# ---------- side quests
rew = {q["id"]: q["rewards"] for q in story["side_quests"]}
t = f"""# Side quests

{len(guide['side_quests'])} side quests are open from the start, with or without the story. They have their own line at the top left.

{img("sleepwalker-door", "The door on the sleepwalker's way")}
{table(["Quest", "Who", "Where", "What to do", "Reward"], [[f"**{q['title']}**", q["giver"], q["place"], q["task"], say(", ".join(rew[q["id"]]))] for q in guide["side_quests"]])}"""
write("side-quests", t)

# ---------- secrets
lock = lambda h: re.sub(r"Alohomora (\d)", r"Alohomora, lock level \1", h)
t = f"""# Secrets

Spoilers: this page gives away all {len(magic['secrets'])} secrets. The Star Chart (Astronomy, Student) points to the nearest one if you would rather look for yourself.

{table(["Secret", "Where", "How", "What you get"], [[f"**{cap(SECRET[s['id']])}**", cap(s["place"]), cap(say(lock(s["how"]))), cap(say(s["reward"]))] for s in magic["secrets"]])}
## Looks to collect

""" + "\n".join(f"- **{l['name']}**: {l['hint']}" for l in magic["looks"]) + f"\n\n## Famous wizard cards\n\n{len(guide['cards'])} cards hide in chocolate frogs. You get no doubles until your album is full.\n\n" + ", ".join(c["name"] for c in guide["cards"]) + ".\n"
write("secrets", t)

# ---------- advancements
GROUP = {"story": "Story", "classes": "Classes", "spells": "Spells", "brooms": "Brooms", "creatures": "Creatures", "relics": "Relics", "explore": "Exploring", "houses": "Houses", "potions": "Potions", "secrets": "Secrets", "side": "Side quests", "bosses": "Bosses", "wandlore": "Wandlore"}
SPOIL = {f"story/{s['id']}" for c in guide["chapters"] for s in c["stages"] if s["spoiler"]}
t = f"# Advancements\n\nAll {len(guide['advancements'])} advancements. Press **L** in the game to see them. Story advancements name the next step. Spoiler steps are left blank here.\n"
for g, n in GROUP.items():
    L = [a for a in guide["advancements"] if a["id"].split("/")[0] == g]
    hidden = lambda a: a["id"] in SPOIL
    nxt = {a["id"]: a for a in L}
    def text(a):
        kids = [b["id"] for b in L if b["parent"] == a["id"]]
        return "*(spoiler)*" if g == "story" and (hidden(a) or any(k in SPOIL for k in kids)) else a["text"]
    t += f"\n## {n}\n\n" + table(["Advancement", "Text"], [[f"**{a['title']}**", text(a)] for a in L])
write("advancements", t)

# ---------- music
print({p.name: len(p.read_text(encoding="utf8")) for p in sorted(OUT.glob("*.md"))})
bad = [(p.name, m) for p in OUT.glob("*.md") for m in re.findall(r"(?<![\w(/`])(?:c\d_\w+|[a-z]+_[a-z_]+|look:\w+|knuts\S*)", p.read_text(encoding="utf8"))]
print("raw ids left:", bad)
