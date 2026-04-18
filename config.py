"""
Configuration constants for the geopolitical news classifier.
All keywords, weights, and thresholds are defined here for easy tuning.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# OpenAI Configuration
OPENAI_MODEL = "gpt-4o"
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Event taxonomy with associated keywords for triage matching
EVENT_KEYWORDS = {
    "Hormuz Closure": [
        "Hormuz", "Strait of Hormuz", "naval mine", "mine", "mining",
        "tanker attack", "vessel attack", "ship attack", "shipping halt",
        "transit halt", "blockade", "war risk insurance", "insurance spike",
        "naval incident", "IRGC navy",
        # Iran-specific and shipping disruption
        "IRGC", "Revolutionary Guard", "Iranian navy", "Iranian military",
        "Persian Gulf", "Iranian drone", "tanker seizure", "vessel detained",
        "insurance premium", "shipping suspended", "port closure",
        # Oil tanker/shipping specific
        "oil tanker", "crude tanker", "VLCC", "supertanker", "oil shipment",
        "tanker detained", "tanker seized", "oil cargo", "crude shipment",
        "tanker hijack", "piracy", "oil vessel",
        # Iranian actors
        "Iran", "Tehran", "Khamenei", "Raisi", "Quds Force",
        # Strategic waterways
        "Gulf of Oman", "Arabian Sea", "Shatt al-Arab",
        # Iranian ports
        "Bandar Abbas", "Bushehr", "Assaluyeh"
    ],
    "Kharg/Khark Attack or Seizure": [
        "Kharg", "Khark", "oil terminal", "export terminal",
        "amphibious landing", "landing", "seize", "takeover", "capture",
        "export halt", "loading stop", "offshore facilities", "loading jetty",
        # Attack indicators
        "loading halted", "terminal shutdown", "export disruption",
        # Oil export infrastructure
        "crude export", "oil export", "petroleum terminal", "oil port",
        "offshore platform", "oil platform", "export capacity", "oil loading",
        # Action verbs
        "seizes", "captures", "occupies", "storms", "raids"
    ],
    "Critical Gulf Infrastructure Attacks": [
        "refinery", "oil facility", "processing plant", "gas plant",
        "LNG terminal", "desalination", "water plant", "pipeline",
        "pumping station", "Saudi", "UAE", "Fujairah", "Abqaiq",
        "Ras Tanura", "drone strike", "missile strike", "sabotage",
        # Attack indicators
        "explosion", "blast", "fire at facility", "damage reported",
        "casualties", "military strike", "retaliation", "attack on",
        # Oil infrastructure specific
        "oil field", "oilfield", "crude oil", "petroleum", "Aramco",
        "ADNOC", "oil storage", "tank farm", "storage facility",
        "oil depot", "Ghawar", "Safaniya", "Shaybah", "Khurais",
        "Basra oil", "Iraq oil", "Kuwait oil", "oil well", "wellhead",
        # Key ports/facilities
        "Jebel Ali", "Jubail", "Yanbu", "Mina al-Ahmadi", "Basra port",
        # Gulf state actors
        "Saudi Arabia", "MBS", "Mohammed bin Salman", "Qatar", "Bahrain", "Kuwait",
        # Action verbs
        "strikes", "bombs", "shells", "fires upon", "shoots down",
        # Escalation language
        "unprecedented", "major escalation", "emergency meeting", "crisis talks"
    ],
    "Direct Entry of Saudi/UAE/Coalition Forces": [
        "coalition", "multinational force", "ground forces",
        "troop deployment", "amphibious operation", "Saudi intervention",
        "UAE intervention", "joint operation", "allied response",
        "escalation", "regional war",
        # Military action terms
        "Tehran threatens", "military buildup", "carrier strike group",
        "US forces", "military response",
        # Oil supply disruption context
        "oil supply threat", "supply disruption", "OPEC crisis",
        "oil weapon", "oil embargo", "production halt", "output cut",
        # US Military
        "US Navy", "Fifth Fleet", "CENTCOM", "Pentagon", "USS", "aircraft carrier",
        # Regional actors
        "Israel", "IDF", "Netanyahu", "Hezbollah", "Nasrallah",
        # Escalation language
        "ultimatum", "deadline", "vows retaliation", "crossed red line",
        "act of war", "casus belli", "provocation", "brink of war",
        "military action", "deploys", "invades",
        # Severity terms
        "evacuate", "shelter in place", "state of emergency"
    ],
    "Red Sea / Bab el-Mandeb Escalation": [
        "Houthis", "Houthi attacks", "Red Sea", "Bab el-Mandeb",
        "merchant vessels", "cargo ships", "shipping reroute", "diversion",
        "naval escort", "convoy",
        # Shipping disruption
        "Suez Canal", "shipping lane", "commercial vessel", "container ship",
        "rerouting", "Cape of Good Hope",
        # Oil shipping specific
        "oil tanker Red Sea", "crude shipment delayed", "tanker reroute",
        "shipping insurance", "freight rates", "oil transport", "Yemen coast",
        # Yemen/regional
        "Yemen", "Sanaa", "Aden", "Hamas", "Gaza",
        # Action verbs
        "intercepts", "fires upon", "targets", "hits"
    ],
    "Regional Conflict Escalation": [
        # Conflict zones
        "Gaza", "West Bank", "Lebanon", "Syria", "Iraq",
        # Actors
        "Hezbollah", "Hamas", "IDF", "Israel", "Iran proxy",
        # Escalation indicators
        "ground invasion", "airstrikes", "rocket barrage", "missile launch",
        "retaliatory strike", "cross-border attack", "incursion",
        # Severity
        "war declaration", "full-scale war", "regional conflict", "multi-front war",
        "Strait of Tiran"
    ]
}

# Negative keywords for triage filtering (reduce false positives)
NEGATIVE_KEYWORDS = [
    # Speculative/Historical
    "simulation", "war game", "wargame", "historical", "years ago",
    "decade ago", "fictional", "hypothetical", "analyst warns",
    "could happen", "might happen", "in the past", "retrospective",
    "anniversary", "fiction", "novel", "film", "movie",
    # Financial/Business noise
    "earnings report", "quarterly results", "stock market", "share price",
    "investor call", "profit margin", "revenue growth", "market cap",
    "trading session", "futures contract", "oil futures", "stock price",
    "quarterly earnings", "dividend", "IPO", "merger acquisition",
    # General news noise
    "weather forecast", "sports", "celebrity", "election poll",
    "diplomatic visit", "trade deal", "sanctions relief", "tourism",
    "cultural event", "entertainment", "recipe", "lifestyle",
    # Speculative/non-actionable
    "expert opinion", "think tank", "forecast", "prediction",
    "scenario", "what if", "unlikely", "improbable", "speculation",
    # Climate/Energy transition (not geopolitical risk)
    "climate summit", "renewable energy", "solar panel", "electric vehicle",
    "carbon emissions", "green energy", "sustainability",
    # Oil market noise (routine, not geopolitical)
    "oil price", "crude price", "Brent crude", "WTI", "price per barrel",
    "oil demand", "demand outlook", "inventory report", "stockpile",
    "EIA report", "API report", "weekly inventory", "oil inventory",
    "OPEC meeting", "OPEC+ meeting", "production quota", "output agreement",
    "oil rally", "oil slump", "price surge", "price drop", "oil trading",
    "barrel per day forecast", "demand growth", "supply glut", "oversupply",
    # Oil company business news (not geopolitical)
    "oil company earnings", "profit results", "shareholder", "annual report",
    "CEO statement", "board meeting", "corporate strategy", "investment plan",
    "drilling rights", "exploration license", "new discovery", "oil reserves",
    # Routine oil operations
    "scheduled maintenance", "planned outage", "routine inspection",
    "maintenance shutdown", "turnaround", "refinery maintenance",
    # Opinion/Analysis (not breaking news)
    "op-ed", "editorial", "opinion piece", "commentary",
    "according to analysts", "experts say", "sources suggest",
    "market analysts", "industry experts", "observers note",
    # Historical references
    "during the 1980s", "Gulf War", "Iran-Iraq war", "Desert Storm",
    "in retrospect", "looking back", "historically", "decades ago",
    "Cold War", "World War", "history lesson", "archival",
    # Routine diplomacy (not crisis)
    "bilateral talks", "state visit", "summit meeting", "negotiations continue",
    "dialogue", "diplomatic channels", "ambassador", "embassy",
    "trade negotiations", "economic forum", "cultural exchange",
    # Academic/Research
    "research paper", "university study", "academic", "thesis",
    "peer-reviewed", "journal article", "conference paper"
]

# Scoring weights for risk calculation
RISK_WEIGHTS = {"physical": 0.45, "escalation": 0.35, "evidence": 0.20}

# Scoring weights for confidence calculation
CONFIDENCE_WEIGHTS = {"evidence": 0.5, "signal": 0.3, "model": 0.2}

# Triage override: if article matches this many positive keywords,
# it passes even with weak negative signals
POSITIVE_OVERRIDE_THRESHOLD = 3
