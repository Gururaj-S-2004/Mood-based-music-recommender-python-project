"""
Mood-Based Music Recommender — Flask Backend (v3)
Run: pip install flask   then   python app.py
Visit: http://localhost:5000
"""

from flask import Flask, request, jsonify, send_from_directory
import random, re, os

app = Flask(__name__, static_folder="static")

# ── Lexicons ─────────────────────────────────────────────
POSITIVE_WORDS = {
    "happy","great","amazing","wonderful","fantastic","excited",
    "joy","joyful","love","loved","awesome","brilliant","cheerful",
    "good","excellent","glad","thrilled","ecstatic","elated",
    "blessed","grateful","hopeful","inspired","motivated","energetic",
    "proud","content","peaceful","calm","relaxed","refreshed",
    "positive","optimistic","confident","powerful","alive","free",
    "blissful","radiant","glowing","vibrant","enthusiastic","upbeat",
    "pleased","delighted","overjoyed","pumped","winning"
}
NEGATIVE_WORDS = {
    "sad","unhappy","depressed","miserable","awful","terrible",
    "horrible","bad","anxious","worried","stressed","tired",
    "exhausted","angry","frustrated","upset","lonely","lost",
    "broken","pain","hurt","cry","crying","tears","hopeless",
    "helpless","empty","numb","drained","overwhelmed","bored",
    "confused","afraid","scared","nervous","guilty","ashamed",
    "jealous","bitter","disappointed","heartbroken","gloomy",
    "dark","heavy","stuck","failed","failure","hate"
}
INTENSIFIERS = {
    "very":1.5,"really":1.4,"extremely":1.8,"so":1.3,
    "absolutely":1.7,"incredibly":1.6,"super":1.4,"quite":1.2,
    "totally":1.5,"completely":1.6,"deeply":1.4,"truly":1.3
}
NEGATIONS = {"not","no","never","don't","doesn't","didn't",
             "can't","won't","isn't","wasn't","barely","hardly"}

# ── Large artist pools (2024–2026 artists, 10+ per mood) ─
# Each entry: {name, song, yt_id}
# yt_id = YouTube video ID so frontend can grab thumbnail automatically
MOOD_MUSIC_MAP = {
    "very_positive": {
        "label":"Very Positive","emoji":"😄",
        "color":"#FF6B6B","glow":"rgba(255,107,107,0.4)",
        "genres":["Pop","Dance / EDM","Hyperpop","Afrobeats","House","K-Pop"],
        "tempo":"Fast · 120–140 BPM","energy":5,
        "description":"You're on top of the world! Let's match that electric energy.",
        "artists":[
            {"name":"Sabrina Carpenter",  "song":"Espresso",               "yt_id":"eVli-tstM5E"},
            {"name":"Charli XCX",         "song":"360",                    "yt_id":"tXbGHUs2R4c"},
            {"name":"Doechii",            "song":"Anxiety",                "yt_id":"QGXN8ETDQ2A"},
            {"name":"KATSEYE",            "song":"Gnarly",                 "yt_id":"jOUq7N_JxqU"},
            {"name":"Tate McRae",         "song":"Greedy",                 "yt_id":"JzBHDlDKaHI"},
            {"name":"Doja Cat",           "song":"Paint The Town Red",     "yt_id":"SBjQ9tuuTJQ"},
            {"name":"Ice Spice",          "song":"Deli",                   "yt_id":"JlDaFLVKtFk"},
            {"name":"GloRilla",           "song":"TGIF",                   "yt_id":"9A5fJ8JME2o"},
            {"name":"Gracie Abrams",      "song":"That's So True",         "yt_id":"VFWKPxM8jHo"},
            {"name":"Benson Boone",       "song":"Beautiful Things",       "yt_id":"cBTBCSBGdVU"},
            {"name":"Chappell Roan",      "song":"Hot To Go!",             "yt_id":"bM4R_-S7_Pc"},
            {"name":"Lady Gaga",          "song":"Die With A Smile",       "yt_id":"kPa7bsKwL-c"},
        ]
    },
    "positive": {
        "label":"Positive","emoji":"🙂",
        "color":"#FFB347","glow":"rgba(255,179,71,0.4)",
        "genres":["Indie Pop","R&B","Neo-Soul","Alt-Pop","Bedroom Pop"],
        "tempo":"Moderate-Fast · 100–120 BPM","energy":4,
        "description":"Good vibes! Here's something warm that matches your mood.",
        "artists":[
            {"name":"Olivia Rodrigo",     "song":"vampire",                "yt_id":"RlPNh_PBZb4"},
            {"name":"SZA",               "song":"Snooze",                  "yt_id":"5jlI4uzZGjk"},
            {"name":"Billie Eilish",      "song":"BIRDS OF A FEATHER",     "yt_id":"jyOFtw91zqE"},
            {"name":"PinkPantheress",     "song":"Boy's a liar Pt. 2",     "yt_id":"jNQXAC9IVRw"},
            {"name":"Lola Young",         "song":"Messy",                  "yt_id":"trVSVFVE0m8"},
            {"name":"Ravyn Lenae",        "song":"Love Me Not",            "yt_id":"r5cNRVBAnew"},
            {"name":"Rema",              "song":"Calm Down",               "yt_id":"WcIcVapfqXw"},
            {"name":"Tyla",              "song":"Water",                   "yt_id":"tQ0yjYMxFAk"},
            {"name":"Ayra Starr",        "song":"Rush",                    "yt_id":"d0fFU2GrhnY"},
            {"name":"sombr",             "song":"this is what heartbreak feels like","yt_id":"u0YXBDI5lLk"},
            {"name":"Gigi Perez",        "song":"Sailor Song",             "yt_id":"7O5_KCg9QOE"},
            {"name":"Sabrina Carpenter", "song":"Please Please Please",    "yt_id":"cJ6pKh2SyJo"},
        ]
    },
    "neutral": {
        "label":"Neutral","emoji":"😐",
        "color":"#A8DADC","glow":"rgba(168,218,220,0.4)",
        "genres":["Lo-Fi","Indie","Alt-R&B","Chillhop","Dream Pop"],
        "tempo":"Moderate · 80–100 BPM","energy":3,
        "description":"Feeling balanced? These genres keep things smooth and steady.",
        "artists":[
            {"name":"Frank Ocean",        "song":"Nights",                 "yt_id":"6lBjLQmSZbE"},
            {"name":"Clairo",            "song":"Softly",                  "yt_id":"Gd9OhYroLN0"},
            {"name":"Rex Orange County", "song":"Loving Is Easy",          "yt_id":"VN67eNVaqB4"},
            {"name":"Steve Lacy",        "song":"Bad Habit",               "yt_id":"DXnSPgBFVBk"},
            {"name":"Daniel Caesar",     "song":"Best Part",               "yt_id":"NHHONttGpBE"},
            {"name":"Dominic Fike",      "song":"3 Nights",                "yt_id":"CGbsfdWxZEk"},
            {"name":"Omar Apollo",       "song":"Evergreen",               "yt_id":"ZTMFiDiHCBk"},
            {"name":"Snoh Aalegra",      "song":"Whoa",                    "yt_id":"Bq1jmV7rcNc"},
            {"name":"beabadoobee",       "song":"See Through",             "yt_id":"2eTpPmGFOaQ"},
            {"name":"Still Woozy",       "song":"Goodie Bag",              "yt_id":"mXHNBPFmQKA"},
            {"name":"Conan Gray",        "song":"Memories",                "yt_id":"D1IM_dCDvq4"},
            {"name":"Ricky Montgomery", "song":"Line Without a Hook",       "yt_id":"nLCKbSM3Lj4"},
        ]
    },
    "negative": {
        "label":"Negative","emoji":"😔",
        "color":"#7B9EA6","glow":"rgba(123,158,166,0.4)",
        "genres":["Indie Folk","Sad Pop","Emo","Piano Ballads","Alt-Rock"],
        "tempo":"Slow-Moderate · 60–90 BPM","energy":2,
        "description":"It's okay to feel this way. Here's something honest to sit with.",
        "artists":[
            {"name":"Olivia Rodrigo",    "song":"drivers license",         "yt_id":"ZmDBbnmKpqQ"},
            {"name":"Noah Kahan",        "song":"Stick Season",            "yt_id":"Bqjq1IhO-SY"},
            {"name":"Gracie Abrams",     "song":"I Love You, I'm Sorry",   "yt_id":"Rv4TvD7FMJA"},
            {"name":"sombr",            "song":"back to friends",           "yt_id":"0uH2wWsaFYg"},
            {"name":"Lizzy McAlpine",    "song":"ceilings",                "yt_id":"rGKfHGMBEwE"},
            {"name":"Laufey",           "song":"From The Start",            "yt_id":"UyXlPOON_WI"},
            {"name":"Phoebe Bridgers",  "song":"Garden Song",              "yt_id":"ctyBreBmBXg"},
            {"name":"Role Model",       "song":"blind",                    "yt_id":"vRYCPb2XYEM"},
            {"name":"d4vd",             "song":"Romantic Homicide",        "yt_id":"eB4tSGMzHF0"},
            {"name":"Samia",            "song":"Big Wheel",                "yt_id":"HtJcHGtAZ_g"},
            {"name":"Conan Gray",       "song":"Heather",                  "yt_id":"G-uMrGRT9GM"},
            {"name":"Holly Humberstone","song":"Scarlett",                 "yt_id":"Wqof7X03oaA"},
        ]
    },
    "very_negative": {
        "label":"Very Negative","emoji":"😢",
        "color":"#6A5ACD","glow":"rgba(106,90,205,0.4)",
        "genres":["Ambient","Slowcore","Dream Pop","Post-Rock","Neoclassical"],
        "tempo":"Slow · 40–70 BPM","energy":1,
        "description":"Take a breath. These calming sounds are here to hold you gently.",
        "artists":[
            {"name":"Billie Eilish",     "song":"when the party's over",   "yt_id":"pbMwTqkKSps"},
            {"name":"Laufey",           "song":"Valentine",                "yt_id":"Lbv-hBdE3gc"},
            {"name":"Mitski",           "song":"Nobody",                   "yt_id":"qooWnw5rEcI"},
            {"name":"Japanese Breakfast","song":"Paprika",                 "yt_id":"lX4hzMCqy8Q"},
            {"name":"Novo Amor",        "song":"Anchor",                   "yt_id":"l5oeJT5GCYA"},
            {"name":"Cigarettes After Sex","song":"Apocalypse",            "yt_id":"OcNTSAtHpRI"},
            {"name":"The Japanese House","song":"Saw You In A Dream",      "yt_id":"WX2FQ6P-OAY"},
            {"name":"MARO",             "song":"Clichê",                   "yt_id":"QwrVqIkVTN8"},
            {"name":"Snail Mail",       "song":"Valentine",                "yt_id":"ioMAoTxra0M"},
            {"name":"Hand Habits",      "song":"placeholder",              "yt_id":"PsBvDp3KVQM"},
            {"name":"Sufjan Stevens",   "song":"Death With Dignity",       "yt_id":"GdBCQMFCKAE"},
            {"name":"Nick Drake",       "song":"Pink Moon",                "yt_id":"aLi3m4t5_Kk"},
        ]
    }
}

def tokenize(text):
    return re.findall(r"[a-z']+", text.lower())

def score_sentiment(tokens):
    score, i = 0.0, 0
    while i < len(tokens):
        word = tokens[i]
        if word in NEGATIONS:
            j, sub = i+1, 0.0
            while j < min(i+4, len(tokens)):
                w = tokens[j]
                if w in POSITIVE_WORDS: sub += 1.0
                elif w in NEGATIVE_WORDS: sub -= 1.0
                j += 1
            score -= sub; i = j; continue
        mult = INTENSIFIERS.get(word, 1.0)
        if i+1 < len(tokens):
            nw = tokens[i+1]
            if nw in POSITIVE_WORDS:   score += mult; i += 2; continue
            elif nw in NEGATIVE_WORDS: score -= mult; i += 2; continue
        if word in POSITIVE_WORDS: score += 1.0
        elif word in NEGATIVE_WORDS: score -= 1.0
        i += 1
    return score

def normalise(score, n):
    if n == 0: return 0.0
    return max(-1.0, min(1.0, score / max(1, n**0.5)))

def get_category(s):
    if s >= 0.45:   return "very_positive"
    elif s >= 0.10:  return "positive"
    elif s >= -0.10: return "neutral"
    elif s >= -0.45: return "negative"
    else:            return "very_negative"

@app.route("/")
def index():
    return send_from_directory("static", "index.html")

@app.route("/analyse", methods=["POST"])
def analyse():
    data = request.get_json()
    text = data.get("text", "").strip()
    if not text:
        return jsonify({"error": "Please enter how you're feeling."}), 400
    tokens = tokenize(text)
    raw    = score_sentiment(tokens)
    norm   = normalise(raw, len(tokens))
    cat    = get_category(norm)
    rec    = MOOD_MUSIC_MAP[cat]
    # Shuffle entire pool and pick 4 — always different!
    pool   = rec["artists"][:]
    random.shuffle(pool)
    picked = pool[:4]
    return jsonify({
        "score":       round(norm, 3),
        "category":    cat,
        "label":       rec["label"],
        "emoji":       rec["emoji"],
        "color":       rec["color"],
        "glow":        rec["glow"],
        "description": rec["description"],
        "genres":      rec["genres"],
        "tempo":       rec["tempo"],
        "energy":      rec["energy"],
        "artists":     picked
    })

if __name__ == "__main__":
    os.makedirs("static", exist_ok=True)
    print("\n🎵  Mood Music Recommender v3 → http://localhost:5000\n")
    app.run(debug=True)
