"""Generate a 2.5–3 minute Ultimate King-style underdog fantasy story starring KAEEL.

Outputs:
- output/story.txt: first-person Hinglish VO, one paragraph per scene (used by TTS/video pipeline).
- output/story-title.txt: title.
- output/shot-list.md: timestamps, visual prompts, and short bold caption cues.
- output/scene-prompts.json: machine-readable scene data for a future 3D scene renderer.

The approved KAEEL reference image remains the authority for his exact appearance.
Do not invent or alter his face, hair, proportions, or base armor identity.
"""
from pathlib import Path
import json

# Fixed series canon: do not randomize these identities between episodes.
HERO = "KAEEL"
RIVAL = "VEYRON"
MASTERS = [
    {"name": "SOLARION", "element": "Solar Fire", "look": "radiant gold-orange flame sigils"},
    {"name": "TEMPESTRA", "element": "Storm Speed and Time", "look": "electric blue lightning and clock-rift trails"},
    {"name": "TITANOR", "element": "Gravity and Kinetic Force", "look": "heavy stone-metal armor and violet gravity fields"},
    {"name": "MORVANE", "element": "Forgotten Eclipse and Absorption", "look": "ancient charcoal eclipse robes, dim violet-black aura"},
]
FINAL_FORM = "ECLIPSE SOVEREIGN"

SCENES = [
    {
        "time": "00:00–00:15", "name": "The Four Masters",
        "vo": "Aaj mera pandrahva birthday tha. Is kingdom mein har warrior ko ek master choose karna padta hai. Solarion ki aag, Tempestra ki speed, Titanor ki gravity... aur phir tha Morvane. Woh master jise duniya bhool chuki thi. Maine usi ko choose kiya.",
        "visual": "Vertical 9:16 Roblox-inspired stylized 3D fantasy kingdom plaza at sunrise. KAEEL stands centre, preserving the exact approved reference-image face, hair, proportions and base armor. Four towering master statues behind him: Solarion with gold fire, Tempestra with blue lightning, Titanor with gravity stones, Morvane in a dim eclipse silhouette. Wide establishing crane shot pushes into KAEEL close-up; volumetric sun rays, drifting embers, detailed blocky fantasy architecture.",
        "caption": "THE CHOICE"
    },
    {
        "time": "00:15–00:29", "name": "The Mockery",
        "vo": "Poora town hansne laga. Veyron, kingdom ka prodigy, Solarion ke saamne khada tha. Usne kaha, 'Tumne ek dead master choose kiya hai.' Baaki masters bhi chup rahe. Lekin maine apna decision nahi badla.",
        "visual": "Town square crowd of stylized 3D blocky citizens laughing and pointing. Veyron in consistent white-and-gold champion armor stands beside Solarion, confident smirk. KAEEL remains visually identical to reference, isolated in foreground. Low-angle rival shot, fast whip-pan to KAEEL's calm eyes, sharp sunlight versus Morvane's shadow; subtle crowd reactions and cloth movement.",
        "caption": "THEY LAUGH"
    },
    {
        "time": "00:29–00:44", "name": "No Progress",
        "vo": "Training shuru hui. Main roz girta, uthta aur phir try karta. Doosre warriors ke haathon mein naye weapons aur giant powers aa rahe the. Mere andar kuch bhi change nahi ho raha tha. Kabhi kabhi mujhe bhi laga, shayad sab sahi keh rahe the.",
        "visual": "Training montage in a mountain arena. KAEEL repeats sword drills, falls into dust, gets up and tries again; no visible power upgrade. Background rivals unlock oversized elemental weapons and glowing auras. Dynamic tracking shots, quick match cuts, dust bursts, moving targets, changing weather from day to dusk. Keep KAEEL's base design unchanged.",
        "caption": "NO POWER"
    },
    {
        "time": "00:44–00:59", "name": "Morvane's Secret",
        "vo": "Phir ek raat Morvane mere saamne aaya. Usne kaha, 'Tumhe power di nahi jayegi. Tum use samajhkar evolve karoge.' Usne mujhe ek forbidden ability di: Absorption. Jo attack mujhe todne aayega, main usse seekh sakta tha.",
        "visual": "Ancient underground eclipse shrine. Morvane emerges from a cracked obsidian seal; floating runes orbit KAEEL. A small dark-violet orb enters KAEEL's chest and forms a controlled eclipse sigil. Slow 180-degree orbit camera, close-up on hands and eyes, black-violet particles, volumetric shafts, stone fragments levitating. No permanent redesign yet.",
        "caption": "ABSORB"
    },
    {
        "time": "00:59–01:15", "name": "Gauntlet One — Titanor's Champion",
        "vo": "Tournament ka pehla opponent Titanor ka champion tha. Uska har punch zameen ko tod deta. Main seedha takraya, toh hawa mein uchhal gaya. Is baar maine uski force ko roka nahi. Maine uska pattern absorb kiya, gravity ko reverse kiya... aur usi ke weight se use hara diya.",
        "visual": "Tournament arena, colossal stone-metal fighter slams the floor, shockwave cracks race outward. KAEEL dodges, skids, studies the impact, then absorbs violet kinetic runes. He reverses the gravity field and launches the heavy opponent into a controlled arena barrier. Low ground-level impact camera, rapid orbit during counter, debris simulation, readable action silhouettes.",
        "caption": "FORCE REVERSED"
    },
    {
        "time": "01:15–01:31", "name": "Gauntlet Two — Tempestra's Runner",
        "vo": "Doosri fight mein opponent itna fast tha ki uske moves dikhte hi nahi the. Har second mere liye ek trap tha. Maine uski speed ko copy nahi kiya. Maine uske time gap ko absorb kiya, ek pal ko slow kiya... aur uske agle move se pehle hi pahunch gaya.",
        "visual": "Blue-lit arena with Tempestra's speed champion blinking between positions, leaving electric afterimages and clock-rift distortions. KAEEL tracks repeating time gaps, absorbs a blue temporal ring, briefly slows the environment, then steps ahead of the opponent's next dash. Side-tracking camera, speed-ramp, frozen debris, lightning streaks, clean readable motion.",
        "caption": "TIME BROKEN"
    },
    {
        "time": "01:31–01:48", "name": "Final Boss — Veyron",
        "vo": "Final round mein Veyron tha. Usne apna Celestial King form unlock kiya. Golden wings, blazing crown aur itni power ki arena ka sky phatne laga. Uska ultimate attack seedha mujh par gira. Main zameen par tha. Crowd ne aankhein band kar li. Sabko laga, game over.",
        "visual": "Veyron transforms into Celestial King: retain his established face/body identity, upgrade white-gold armor, enormous radiant wings, crown and solar aura. Sky fractures with a massive gold-white ultimate beam. KAEEL is blasted across the arena and lies in a crater. Wide aerial destruction shot, then intimate ground-level KAEEL close-up; crowd and masters react in stunned silence, dust and sparks drift.",
        "caption": "GAME OVER"
    },
    {
        "time": "01:48–02:04", "name": "The Eclipse Awakens",
        "vo": "Lekin Morvane ki awaaz mere andar goonji. 'Abhi tumne apni asli limit dekhi hi nahi.' Maine aankhein kholi. Saari absorbed powers ek saath jag uthi. Andhera mere around phaila, aur mera final evolution shuru hua.",
        "visual": "KAEEL rises slowly from crater. Keep exact reference face, hair, body proportions and recognizable base armor; layer an evolved dark-eclipse armor upgrade over it. Shadow-violet wings unfold, an eclipse crown forms above the head, black-gold aura pulses. Camera starts close on hand, circles upward into heroic low angle; ground lifts, clouds spiral, energy ribbons and dramatic rim light.",
        "caption": "AWAKEN"
    },
    {
        "time": "02:04–02:22", "name": "Absorb the Ultimate",
        "vo": "Veyron ne apna sabse bada attack dobara chhoda. Is baar main peeche nahi hata. Maine us attack ko apne andar kheench liya. Solar fire, gravity aur broken time... sab eclipse energy ke saath merge ho gaye. Ek nayi beast-like energy form mere peeche khadi ho gayi.",
        "visual": "Veyron fires a colossal celestial beam. KAEEL's wings spread and the beam bends into a vortex, absorbed into an eclipse core. Behind KAEEL, a gigantic spectral beast made of gold fire, violet gravity rings and blue time lightning assembles. Continuous forward dolly, rotating energy ribbons, high-detail particles, shockwave ripples, dramatic scale contrast.",
        "caption": "EVOLVE AGAIN"
    },
    {
        "time": "02:22–02:39", "name": "The Final Strike",
        "vo": "Maine apni nayi power ko ek hi strike mein release kiya. Eclipse beast roar karte hue Veyron ki taraf daudi. Dono attacks takraye, aur poora arena roshni se bhar gaya. Jab dhuaan hata, Veyron haar chuka tha. Main ab bhi khada tha.",
        "visual": "KAEEL launches the evolved eclipse beast as a focused beast-shaped blast. Veyron counters; both collide in a huge but readable mid-air impact. A circular eclipse shockwave expands across the arena. Camera tracks behind KAEEL, cuts to wide collision, then slow-motion dust clearing to reveal defeated Veyron and standing KAEEL. Strong contrast, volumetric light, controlled debris.",
        "caption": "THE LAST STRIKE"
    },
    {
        "time": "02:39–02:55", "name": "The Forgotten Legend",
        "vo": "Arena mein sannata chha gaya. Veyron ne sar jhuka diya. Teenon famous masters ne bhi Morvane ke saamne bow kiya. Jise duniya bhool gayi thi, woh phir legend ban gaya. Aur mujhe mila ek naya title: Eclipse Sovereign. Yeh end nahi... meri asli journey ki shuruaat thi.",
        "visual": "Golden sunrise returns over the tournament arena. Veyron, the three masters and the crowd bow toward KAEEL and Morvane. KAEEL stands centre in evolved eclipse form, wings folding, crown and aura fading to a controlled glow; preserve recognizable identity. Slow crane rise, confetti-like glowing particles, cinematic wide final tableau, title reveal: KAEEL — ECLIPSE SOVEREIGN.",
        "caption": "NEW LEGEND"
    },
]

def main():
    output = Path("output")
    output.mkdir(exist_ok=True)
    title = "THE FORGOTTEN MASTER: RISE OF THE ECLIPSE SOVEREIGN"
    # Keep one narration paragraph per scene so the existing voice/video scripts
    # can consume it without parsing the shot-list document.
    (output / "story.txt").write_text("\n\n".join(s["vo"] for s in SCENES) + "\n", encoding="utf-8")
    (output / "story-title.txt").write_text(title + "\n", encoding="utf-8")

    lines = [
        "# " + title,
        "",
        "**Format:** 9:16 vertical | **Target runtime:** 2:55 | **Style:** Roblox-inspired stylized 3D fantasy cinematic",
        "",
        "## Fixed story canon",
        f"- Protagonist: **{HERO}**",
        f"- Rival: **{RIVAL}**",
        "- Masters: " + "; ".join(f"{m['name']} — {m['element']}" for m in MASTERS),
        f"- Evolved/Final Form: **{FINAL_FORM}**",
        "- KAEEL's exact appearance must follow the approved reference image; never redesign his identity.",
        "",
        "## First-person VO, visual prompts and caption cues",
    ]
    for i, scene in enumerate(SCENES, 1):
        lines += [
            "",
            f"### Scene {i:02d} — {scene['name']} ({scene['time']})",
            f"**VO:** {scene['vo']}",
            f"**Visual prompt:** {scene['visual']}",
            f"**Caption cue:** **{scene['caption']}**",
        ]
    (output / "shot-list.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (output / "scene-prompts.json").write_text(json.dumps({
        "title": title, "format": "9:16", "target_runtime": "2:55",
        "protagonist": HERO, "rival": RIVAL, "masters": MASTERS,
        "final_form": FINAL_FORM, "scenes": SCENES
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Generated {len(SCENES)}-scene story and shot list: {title}")
    print(f"Fixed hero: {HERO} | Rival: {RIVAL} | Final form: {FINAL_FORM}")

if __name__ == "__main__":
    main()
