"""Generate an original Hinglish fantasy/mystery story starring KAEEL.

KAEEL is the permanent lead character of KahaniVerse AI. Keep his identity
consistent in every story. Do not invent a different lead or rename him.
The visual appearance is governed by the approved user reference image; this
script does not redefine his face, hair, proportions, or base outfit.
"""
from datetime import datetime
from pathlib import Path
import random

STORY_SEEDS = [
    {
        "title": "The Door Beneath the City",
        "world": "an ancient city built above a sealed underground kingdom",
        "mystery": "a glowing symbol that appears on KAEEL's hand every midnight",
        "threat": "a forgotten guardian that can erase memories",
        "reveal": "the guardian is protecting the city from something even older",
        "choice": "save the city by opening the seal, or keep the truth buried",
    },
    {
        "title": "The Last Player Online",
        "world": "a deserted fantasy game world where the sky has stopped moving",
        "mystery": "a message addressed to KAEEL from a player who vanished years ago",
        "threat": "a shadow warrior copying KAEEL's every move",
        "reveal": "the shadow is a warning from a future version of the world",
        "choice": "destroy the world gate, or enter it and face what is waiting",
    },
    {
        "title": "The Crown That Chose Nobody",
        "world": "a kingdom where magical crowns choose the strongest warrior",
        "mystery": "an ancient crown that stays dark whenever KAEEL approaches",
        "threat": "a champion who steals the powers of defeated warriors",
        "reveal": "the crown is testing courage, not strength",
        "choice": "fight for the throne, or risk everything to protect the people",
    },
    {
        "title": "The Hour That Disappeared",
        "world": "a mountain fortress trapped inside a repeating night",
        "mystery": "a clock that moves only when KAEEL tells the truth",
        "threat": "a time hunter collecting the missing minutes",
        "reveal": "KAEEL's forgotten promise started the time loop",
        "choice": "restore the past and lose his powers, or break time forever",
    },
]

def build_story(seed):
    title = seed["title"]
    scenes = [
        f"Kahani ka naam hai: {title}. Ek aisi duniya mein, {seed['world']}.",
        f"KAEEL ko sab normal lag raha tha, jab tak usne {seed['mystery']} nahi dekha. "
        "Usne bhaagne ke bajaye sach jaanne ka faisla kiya.",
        f"Raasta aasaan nahi tha. Har mod par naye traps, ajeeb creatures aur purane raaz uska intezaar kar rahe the. "
        "Lekin KAEEL har challenge ke saath aur zyada focused hota gaya.",
        f"Phir saamne aaya asli khatra: {seed['threat']}. "
        "Uski power ke saamne KAEEL ki saari training kam pad rahi thi.",
        f"Jab sab kuch khatam hota hua laga, tab ek sach saamne aaya: {seed['reveal']}. "
        "KAEEL samajh gaya ki asli test uski power ka nahi, uske decision ka hai.",
        f"Ab uske saamne sirf ek raasta tha: {seed['choice']}. "
        "Usne gehri saans li aur apni poori himmat ke saath aage badha.",
        "Agle hi pal ek zabardast energy blast se poori duniya roshan ho gayi. "
        "Dhool hati, toh KAEEL ab bhi khada tha — lekin uski journey abhi khatam nahi hui thi.",
        "Kyunki door andhere mein ek naya symbol chamak raha tha. Aur is baar, us par KAEEL ka naam likha tha.",
        "Agar tum KAEEL ki next journey dekhna chahte ho, KahaniVerse AI ko follow karo. Stories Beyond Imagination.",
    ]
    return title, scenes

def main():
    random.seed()
    title, scenes = build_story(random.choice(STORY_SEEDS))
    output = Path("output")
    output.mkdir(exist_ok=True)
    content = "\n\n".join(scenes)
    (output / "story.txt").write_text(content, encoding="utf-8")
    (output / "story-title.txt").write_text(title + "\n", encoding="utf-8")
    print(f"Generated KAEEL story: {title}")
    print(content)

if __name__ == "__main__":
    main()
