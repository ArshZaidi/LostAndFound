from services.seed import ensure_seeded


async def boot() -> None:
    await ensure_seeded()