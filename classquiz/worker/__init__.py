# SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
#
# SPDX-License-Identifier: MPL-2.0


from arq import cron
from arq.connections import RedisSettings

from classquiz import settings
from classquiz.db import database
from classquiz.helpers.anonymize import anonymize_old_results
from classquiz.worker.storage import clean_editor_images_up, calculate_hash, quiz_update


# skipcq: PYL-W0613
async def anonymize_results(ctx):
    count = await anonymize_old_results()
    if count:
        print(f"Removed the nicknames of {count} results")


async def startup(ctx):
    ctx["db"] = database
    if not ctx["db"].is_connected:
        await ctx["db"].connect()


async def shutdown(ctx):
    if ctx["db"].is_connected:
        await ctx["db"].disconnect()


class WorkerSettings:
    functions = [calculate_hash, quiz_update]
    cron_jobs = [
        cron(clean_editor_images_up, hour={0, 6, 12, 18}, minute=0),
        # Every hour and additionally at the start, in case the server was switched off for a while
        cron(anonymize_results, minute=7, run_at_startup=True),
    ]
    on_startup = startup
    on_shutdown = shutdown
    redis_settings = RedisSettings.from_dsn(str(settings.redis))
