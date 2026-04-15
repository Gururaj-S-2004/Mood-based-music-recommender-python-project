"""
Mood-Based Music Recommender
============================================================
Analyzes a user's text description of their mood using a
simple sentiment scoring approach (lexicon-based), then
recommends music genres, tempo, energy level, and artists.

No third-party libraries required — runs on pure Python 3.
============================================================
"""

import random
import re

# ── Sentiment Lexicon ──────────────────────────────────────
POSITIVE_WORDS = {
    "happy", "great", "amazing", "wonderful", "fantastic", "excited",
    "joy", "joyful", "love", "loved", "awesome", "brilliant", "cheerful",
    "good", "excellent", "glad", "thrilled", "ecstatic", "elated",
    "blessed", "grateful", "hopeful", "inspired", "motivated", "energetic",
    "proud", "content", "peaceful", "calm", "relaxed", "refreshed",
    "positive", "optimistic", "confident", "powerful", "alive", "free",
    "blissful", "radiant", "glowing", "vibrant", "enthusiastic", "upbeat",
    "pleased", "delighted", "overjoyed", "pumped", "winning"
}

NEGATIVE_WORDS = {
    "sad", "unhappy", "depressed", "miserable", "awful", "terrible",
    "horrible", "bad", "anxious", "worried", "stressed", "tired",
    "exhausted", "angry", "frustrated", "upset", "lonely", "lost",
    "broken", "pain", "hurt", "cry", "crying", "tears", "hopeless",
    "helpless", "empty", "numb", "drained", "overwhelmed", "bored",
    "confused", "afraid", "scared", "nervous", "guilty", "ashamed",
    "jealous", "bitter", "disappointed", "heartbroken", "miserable",
    "gloomy", "dark", "heavy", "stuck", "failed", "failure", "hate"
}

INTENSIFIERS = {
    "very": 1.5, "really": 1.4, "extremely": 1.8, "so": 1.3,
    "absolutely": 1.7, "incredibly": 1.6, "super": 1.4, "quite": 1.2,
    "totally": 1.5, "completely": 1.6, "deeply": 1.4, "truly": 1.3
}

NEGATIONS = {"not", "no", "never", "don't", "doesn't", "didn't",
             "can't", "won't", "isn't", "wasn't", "barely", "hardly"}

# ── Mood-to-Music Mapping ─────────────────────────────────
MOOD_MUSIC_MAP = {
    "very_positive": {
        "label":       "Very Positive 😄",
        "genres":      ["Pop", "Dance / EDM", "Upbeat Electronic", "Funk", "House"],
        "tempo":       "Fast  ·  120–140 BPM",
        "energy":      "⚡⚡⚡⚡⚡  Very High",
        "description": "You're on top of the world! Let's match that electric energy.",
        "artists":     ["Dua Lipa", "Bruno Mars", "Pharrell Williams",
                        "Justin Timberlake", "Lizzo", "The Weeknd"]
    },
    "positive": {
        "label":       "Positive 🙂",
        "genres":      ["Indie Pop", "Soft Rock", "Acoustic", "R&B", "Neo-Soul"],
        "tempo":       "Moderate-Fast  ·  100–120 BPM",
        "energy":      "⚡⚡⚡⚡  High",
        "description": "Good vibes! Here's something warm that matches your mood.",
        "artists":     ["Ed Sheeran", "John Mayer", "Corinne Bailey Rae",
                        "H.E.R.", "Jack Johnson", "Ben Harper"]
    },
    "neutral": {
        "label":       "Neutral 😐",
        "genres":      ["Lo-Fi Hip-Hop", "Jazz", "Ambient", "Classical", "Chillhop"],
        "tempo":       "Moderate  ·  80–100 BPM",
        "energy":      "⚡⚡⚡  Medium",
        "description": "Feeling balanced? These genres keep things smooth and steady.",
        "artists":     ["Norah Jones", "Miles Davis", "Nujabes",
                        "Ludovico Einaudi", "Thelonious Monk", "Bonobo"]
    },
    "negative": {
        "label":       "Negative 😔",
        "genres":      ["Indie Folk", "Blues", "Soft Alternative", "Piano Ballads"],
        "tempo":       "Slow-Moderate  ·  60–90 BPM",
        "energy":      "⚡⚡  Low-Medium",
        "description": "It's okay to feel this way. Here's something honest to sit with.",
        "artists":     ["Phoebe Bridgers", "B.B. King", "Bon Iver",
                        "Sufjan Stevens", "Iron & Wine", "Fleet Foxes"]
    },
    "very_negative": {
        "label":       "Very Negative 😢",
        "genres":      ["Ambient", "Meditative", "Soft Classical", "Drone", "Slowcore"],
        "tempo":       "Slow  ·  40–70 BPM",
        "energy":      "⚡  Very Low",
        "description": "Take a breath. These calming genres are here to hold you gently.",
        "artists":     ["Brian Eno", "Max Richter", "Moby",
                        "Stars of the Lid", "Erik Satie", "Explosions in the Sky"]
    }
}


def tokenize(text: str) -> list[str]:
    """Lowercase and split text into word tokens."""
    return re.findall(r"[a-z']+", text.lower())


def score_sentiment(tokens: list[str]) -> float:
    """
    Compute a raw sentiment score using lexicon + intensifiers + negation.
    Returns a float: positive = good mood, negative = bad mood.
    """
    score = 0.0
    i = 0
    while i < len(tokens):
        word = tokens[i]

        # Check for negation window (next 3 words flip sign)
        if word in NEGATIONS:
            # Peek ahead
            j = i + 1
            sub_score = 0.0
            while j < min(i + 4, len(tokens)):
                w = tokens[j]
                if w in POSITIVE_WORDS:
                    sub_score += 1.0
                elif w in NEGATIVE_WORDS:
                    sub_score -= 1.0
                j += 1
            score -= sub_score  # flip sign
            i = j
            continue

        # Check for intensifier before a sentiment word
        multiplier = INTENSIFIERS.get(word, 1.0)
        if i + 1 < len(tokens):
            next_word = tokens[i + 1]
            if next_word in POSITIVE_WORDS:
                score += 1.0 * multiplier
                i += 2
                continue
            elif next_word in NEGATIVE_WORDS:
                score -= 1.0 * multiplier
                i += 2
                continue

        if word in POSITIVE_WORDS:
            score += 1.0
        elif word in NEGATIVE_WORDS:
            score -= 1.0

        i += 1

    return score


def normalise(score: float, n_tokens: int) -> float:
    """Clamp score to [-1, 1] relative to text length."""
    if n_tokens == 0:
        return 0.0
    relative = score / max(1, n_tokens ** 0.5)
    return max(-1.0, min(1.0, relative))


def get_mood_category(normalised_score: float) -> str:
    if normalised_score >= 0.45:
        return "very_positive"
    elif normalised_score >= 0.10:
        return "positive"
    elif normalised_score >= -0.10:
        return "neutral"
    elif normalised_score >= -0.45:
        return "negative"
    else:
        return "very_negative"


def analyse(text: str) -> dict:
    tokens   = tokenize(text)
    raw      = score_sentiment(tokens)
    norm     = normalise(raw, len(tokens))
    category = get_mood_category(norm)
    return {"score": round(norm, 3), "category": category, "tokens": len(tokens)}


def display(analysis: dict, user_text: str):
    cat  = analysis["category"]
    rec  = MOOD_MUSIC_MAP[cat]
    sep  = "─" * 58

    print(f"\n{sep}")
    print("   🎵  MOOD-BASED MUSIC RECOMMENDER  🎵")
    print(sep)
    print(f"   Your input   : \"{user_text[:55]}{'…' if len(user_text)>55 else ''}\"")
    print(f"   Mood Detected: {rec['label']}")
    print(f"   Sentiment    : {analysis['score']:+.3f}  (scale: -1.0 → +1.0)")
    print(f"\n   💬 {rec['description']}")

    print("\n   🎸 Recommended Genres:")
    for g in rec["genres"]:
        print(f"      • {g}")

    print(f"\n   ⏱  Tempo        : {rec['tempo']}")
    print(f"   {rec['energy']}")

    picks = random.sample(rec["artists"], 3)
    print("\n   🎤 Artists You Might Like:")
    for a in picks:
        print(f"      • {a}")

    print(f"{sep}\n")


def main():
    header = "=" * 58
    print(f"\n{header}")
    print("   Welcome to the Mood-Based Music Recommender!")
    print("   Describe how you feel → Instant genre suggestions")
    print(f"{header}")

    while True:
        print()
        user_input = input("   How are you feeling right now?\n   > ").strip()

        if not user_input:
            print("   ⚠  Please enter something about your mood.")
            continue

        result = analyse(user_input)
        display(result, user_input)

        again = input("   Try another mood? (yes / no): ").strip().lower()
        if again not in ("yes", "y"):
            print("\n   🎵 Enjoy your music! Goodbye!\n")
            break


if __name__ == "__main__":
    main()
