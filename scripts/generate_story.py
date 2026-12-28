from datetime import datetime, timezone
import random
from pathlib import Path

# Starter generator: deterministic template-based drafts, not an AI model.
# Replace this with an AI provider only after a free/approved API is configured.

hooks = [
    "रात के सन्नाटे में {place} से किसी ने उसका नाम पुकारा।",
    "उसके फोन पर एक ऐसा संदेश आया, जो उसने खुद को कभी भेजा ही नहीं था।",
    "पुरानी तस्वीर में आज एक नया चेहरा दिखाई दे रहा था।",
]
turns = [
    "दरवाज़ा खुला तो कमरा खाली था, लेकिन पीछे से कदमों की आवाज़ आने लगी।",
    "मैसेज के नीचे लिखा था: 'अब पीछे मत देखना।'",
    "तस्वीर के पीछे आज की तारीख और उसका नाम लिखा था।",
]
endings = [
    "तभी फोन फिर बजा... और स्क्रीन पर कॉल करने वाले का नाम था: 'मैं, अभी।'",
    "उसने मुड़कर देखा—और कहानी वहीं खत्म नहीं हुई।",
    "अगली सुबह तस्वीर में वह अकेला नहीं था।",
]
places = ["पुरानी हवेली", "खाली स्टेशन", "तीसरी मंज़िल", "सुनसान सड़क"]

random.seed(datetime.now(timezone.utc).strftime("%Y-%m-%d-%H"))
story = "\n\n".join([
    random.choice(hooks).format(place=random.choice(places)),
    random.choice(turns),
    random.choice(endings),
    "KahaniVerse AI — Stories Beyond Imagination…"
])
out = Path("output")
out.mkdir(exist_ok=True)
(out / "story.txt").write_text(story + "\n", encoding="utf-8")
print(story)
