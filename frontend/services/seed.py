"""Realistic campus demo seed data. All IDs are stable; safe to re-seed once."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from services import storage

NOW = datetime.now(timezone.utc)


def _iso(days_ago: float) -> str:
    return (NOW - timedelta(days=days_ago)).isoformat()


DEMO_USER = {
    "id": "you",
    "name": "Arsh Kapoor",
    "tag": "BLUE-FOX-42",
    "initials": "AK",
    "department": "Computer Science · Year 3",
    "joined": "2024-08-15",
    "xp": 340,
    "badges": ["first_report", "finder", "verified", "detective"],
}

# (lat, lng) — anchored at a plausible campus location
LOCATIONS = {
    "Central Library": [28.5452, 77.1920],
    "Student Activity Centre": [28.5441, 77.1908],
    "Main Auditorium": [28.5467, 77.1940],
    "Academic Block A": [28.5458, 77.1912],
    "Sports Complex": [28.5439, 77.1946],
    "Cafeteria Quad": [28.5447, 77.1934],
    "Hostel Block C": [28.5474, 77.1922],
    "Bus Bay": [28.5432, 77.1926],
}

CATEGORIES = [
    {"id": "electronics", "label": "Electronics", "icon": "device"},
    {"id": "books", "label": "Books & Notes", "icon": "book"},
    {"id": "keys", "label": "Keys", "icon": "key"},
    {"id": "clothing", "label": "Clothing", "icon": "shirt"},
    {"id": "bags", "label": "Bags", "icon": "bag"},
    {"id": "id-cards", "label": "ID Cards", "icon": "id"},
    {"id": "accessories", "label": "Accessories", "icon": "watch"},
    {"id": "sports", "label": "Sports", "icon": "ball"},
    {"id": "other", "label": "Other", "icon": "box"},
]

SEED_LISTINGS = [
    {
        "id": "lst_001",
        "kind": "lost",
        "title": "AirPods Pro (2nd Gen)",
        "category": "electronics",
        "description": (
            "White AirPods Pro case with a small scuff on the lid hinge. "
            "Last seen at a window desk on the second floor of the Central Library "
            "around 4 PM on Tuesday. The right bud has a tiny mark on the stem."
        ),
        "location": "Central Library",
        "coordinates": LOCATIONS["Central Library"],
        "tags": ["white", "audio", "hinge-scuff", "second-floor"],
        "urgency": "high",
        "bounty": 500,
        "status": "open",
        "owner_tag": "BLUE-FOX-42",  # current demo user's tag; owner is "you"
        "owner_id": "you",
        "created_at": _iso(1.2),
        "color": "ivory",
    },
    {
        "id": "lst_002",
        "kind": "found",
        "title": "Student ID — 'R. Mehta'",
        "category": "id-cards",
        "description": (
            "Found near the cafeteria quad benches. Card is intact, photo clear, "
            "no visible damage. Handed the plastic sleeve to security, keeping the "
            "card safe until claimed. Please describe the lanyard colour to verify."
        ),
        "location": "Cafeteria Quad",
        "coordinates": LOCATIONS["Cafeteria Quad"],
        "tags": ["id", "lanyard", "mehta", "plastic-sleeve"],
        "urgency": "medium",
        "bounty": 0,
        "status": "open",
        "owner_tag": "AMBER-OWL-11",
        "owner_id": "u_amber",
        "created_at": _iso(0.4),
        "color": "emerald",
    },
    {
        "id": "lst_003",
        "kind": "found",
        "title": "Brown Leather Wallet",
        "category": "accessories",
        "description": (
            "Small brown bifold wallet found on the steps outside the Auditorium. "
            "Contains a few cards but no cash. Will hand it to the Lost & Found "
            "Centre at the end of the week if unclaimed."
        ),
        "location": "Main Auditorium",
        "coordinates": LOCATIONS["Main Auditorium"],
        "tags": ["brown", "bifold", "leather", "steps"],
        "urgency": "high",
        "bounty": 0,
        "status": "open",
        "owner_tag": "CORAL-KITE-7",
        "owner_id": "u_coral",
        "created_at": _iso(2.1),
        "color": "ochre",
    },
    {
        "id": "lst_004",
        "kind": "lost",
        "title": "Blue Casio F-91W Watch",
        "category": "accessories",
        "description": (
            "Classic Casio F-91W with a navy rubber strap. Sentimental — a gift "
            "from my grandfather. Lost somewhere between Sports Complex and Bus Bay "
            "during the 6 PM run."
        ),
        "location": "Sports Complex",
        "coordinates": LOCATIONS["Sports Complex"],
        "tags": ["watch", "casio", "navy", "rubber-strap", "sentimental"],
        "urgency": "medium",
        "bounty": 300,
        "status": "open",
        "owner_tag": "SLATE-HERON-3",
        "owner_id": "u_slate",
        "created_at": _iso(3.5),
        "color": "azure",
    },
    {
        "id": "lst_005",
        "kind": "found",
        "title": "Black Casio F-91W",
        "category": "accessories",
        "description": (
            "Black resin strap Casio F-91W found on a bench at the Bus Bay. "
            "Still ticking, date shows the 12th. Strap shows light use."
        ),
        "location": "Bus Bay",
        "coordinates": LOCATIONS["Bus Bay"],
        "tags": ["watch", "casio", "black", "resin", "bench"],
        "urgency": "low",
        "bounty": 0,
        "status": "open",
        "owner_tag": "AMBER-OWL-11",
        "owner_id": "u_amber",
        "created_at": _iso(1.8),
        "color": "slate",
    },
    {
        "id": "lst_006",
        "kind": "lost",
        "title": "Navy Blue Backpack (Puma)",
        "category": "bags",
        "description": (
            "Navy Puma backpack with a torn left shoulder strap. Contains a "
            "Scientific Computing notebook and a green water bottle. Left at "
            "Academic Block A ground floor after a lab."
        ),
        "location": "Academic Block A",
        "coordinates": LOCATIONS["Academic Block A"],
        "tags": ["navy", "puma", "torn-strap", "notebook"],
        "urgency": "medium",
        "bounty": 200,
        "status": "open",
        "owner_tag": "JADE-IBIS-9",
        "owner_id": "u_jade",
        "created_at": _iso(4.2),
        "color": "navy",
    },
    {
        "id": "lst_007",
        "kind": "found",
        "title": "Spectacles — Gold Frame",
        "category": "accessories",
        "description": (
            "Gold wire-frame spectacles in a dark green case found on a table "
            "in the Student Activity Centre. One lens has a faint hairline scratch."
        ),
        "location": "Student Activity Centre",
        "coordinates": LOCATIONS["Student Activity Centre"],
        "tags": ["glasses", "gold", "wire-frame", "green-case"],
        "urgency": "low",
        "bounty": 0,
        "status": "open",
        "owner_tag": "CORAL-KITE-7",
        "owner_id": "u_coral",
        "created_at": _iso(5.0),
        "color": "gold",
    },
    {
        "id": "lst_008",
        "kind": "found",
        "title": "Scientific Computing Notebook",
        "category": "books",
        "description": (
            "Hardbound notebook with the word 'SC' on the cover and a folded "
            "yellow sticky note on page 12. Found at the Hostel C common room."
        ),
        "location": "Hostel Block C",
        "coordinates": LOCATIONS["Hostel Block C"],
        "tags": ["notebook", "hardbound", "yellow-sticky", "sc"],
        "urgency": "low",
        "bounty": 0,
        "status": "open",
        "owner_tag": "AMBER-OWL-11",
        "owner_id": "u_amber",
        "created_at": _iso(6.7),
        "color": "cream",
    },
]

SEED_POSTS = [
    {
        "id": "post_001",
        "author_name": "Campus Security",
        "author_tag": "CAMPUS-OPS",
        "role": "Official",
        "kind": "announcement",
        "title": "Extended Lost & Found hours this week",
        "body": (
            "The Lost & Found Centre (Ground floor, Admin Block) will remain open "
            "until 8 PM from Monday to Thursday this week to clear end-of-term "
            "backlog. Bring a valid campus ID for collection."
        ),
        "created_at": _iso(0.2),
    },
    {
        "id": "post_002",
        "author_name": "Arsh Kapoor",
        "author_tag": "BLUE-FOX-42",
        "role": "Student",
        "kind": "activity",
        "title": "AirPods Pro returned to owner",
        "body": "Matched via tag BLUE-FOX-42 after a 2-hour search. Thanks Foundry!",
        "created_at": _iso(0.9),
    },
    {
        "id": "post_003",
        "author_name": "R. Mehta",
        "author_tag": "AMBER-OWL-11",
        "role": "Student",
        "kind": "activity",
        "title": "Student ID handed to Lost & Found Centre",
        "body": (
            "The ID I found last week is now at the Centre. Please collect it "
            "there directly if it is yours."
        ),
        "created_at": _iso(1.3),
    },
    {
        "id": "post_004",
        "author_name": "Lost & Found Centre",
        "author_tag": "LF-CENTRE",
        "role": "Official",
        "kind": "announcement",
        "title": "Unclaimed items move to central storage weekly",
        "body": (
            "Every Sunday, all unclaimed items in campus bins move to the central "
            "storage. Claims after Sunday require a photo ID at the Centre."
        ),
        "created_at": _iso(2.5),
    },
]

SEED_CHATS = {
    "lst_002": [
        {
            "id": "m1",
            "from": "you",
            "text": "Hi — I think that ID might be mine. The lanyard is a maroon "
                    "fabric strap with a small logo on it.",
            "at": _iso(0.3),
        },
        {
            "id": "m2",
            "from": "them",
            "text": "That matches. Can you meet at the cafeteria quad at 6?",
            "at": _iso(0.2),
        },
    ]
}


async def is_seeded() -> bool:
    v = await storage.get("seeded", None)
    return bool(v)


async def seed_all() -> None:
    await storage.save_listings(SEED_LISTINGS)
    await storage.save_profile(DEMO_USER)
    await storage.save_posts(SEED_POSTS)
    await storage.save_chats(SEED_CHATS)
    await storage.save_saved(["lst_003"])
    await storage.save_verification({"status": "unverified", "verified_at": None})
    await storage.save_prefs({"reduce_motion": False, "theme": "light"})
    await storage.set("seeded", True)


async def ensure_seeded() -> None:
    if not await is_seeded():
        await seed_all()