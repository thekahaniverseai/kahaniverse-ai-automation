
from datetime import datetime
from pathlib import Path
import random

hooks = [
    "Raat ke 3 baje Aarav ke phone par ek unknown number se call aaya.",
    "Meera ko apne phone mein ek aisa video mila jo usne kabhi record nahi kiya tha.",
    "Ek sunsaan railway station par Kabir ko apne naam ki announcement sunai di.",
    "Riya ko har raat exactly 12 baje ek unknown message milta tha.",
    "Aaj uske ghar ke CCTV mein ek aisa insaan dikha jo ghar mein tha hi nahi."
]

middle = [
    "Usne message open kiya. Usmein sirf ek line likhi thi: 'Peeche mat dekhna.'",
    "Usne camera recording check ki, lekin video mein uske peeche koi khada tha.",
    "Achanak lights band ho gayi aur kisi ne dheere se uska naam pukara.",
    "Phone par ek naya message aaya: 'Main tumhare bilkul paas hoon.'",
    "Usne darwaza khola, lekin saamne koi nahi tha. Sirf ek purani photograph padi thi."
]

twists = [
    "Lekin sabse bada shock tab laga jab usne caller ki photo dekhi... woh khud tha!",
    "Video ke last frame mein uska future version camera ki taraf dekhkar muskura raha tha.",
    "Usne gallery check ki. Agli photo mein woh khud gayab tha.",
    "Phone par final message aaya: 'Ab tumhari baari hai.'",
    "CCTV mein ab woh akela nahi tha... uske peeche koi aur bhi khada tha."
]

endings = [
    "Aur tabhi uske peeche se kisi ne kaha... 'Finally, tumne mujhe dekh liya.'",
    "Usne phone band kar diya, lekin message phir bhi screen par aa raha tha.",
    "Subah police ko ghar khaali mila. Lekin phone abhi bhi ring kar raha tha.",
    "Us raat ke baad uska naam kisi ne dobara nahi suna.",
    "Screen black hui aur ek last notification aaya: 'Part 2 soon...'"
]

story = [
    random.choice(hooks),
    random.choice(middle),
    random.choice(twists),
    random.choice(endings),
    "Aisi hi mysterious stories ke liye follow karo KahaniVerse AI.",
    "Stories Beyond Imagination..."
]

content = "\n\n".join(story)

output = Path("output")
output.mkdir(exist_ok=True)
(output / "story.txt").write_text(content, encoding="utf-8")

print(content)
