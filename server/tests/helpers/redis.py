import asyncio


async def wait_for_listener(redis, user_id):
    channel = f"events:{user_id}"
    async with asyncio.timeout(5):
        while not dict(await redis.pubsub_numsub(channel))[channel]:
            await asyncio.sleep(0.01)
