import os
import asyncio
import datetime
from dotenv import load_dotenv
from camoufox.async_api import AsyncCamoufox
from Borgy import borgy_polling
import sys, sdnotify

load_dotenv('./.env.production')

async def polling():
  n = sdnotify.SystemdNotifier()
  try:
    print(f'{datetime.datetime.now()} - Polling run')
    is_not_first_req = False
    os_camoufox = os.getenv("OS_CAMOUFOX")
    headless_camoufox = os.getenv("HEADLESS_CAMOUFOX") if os_camoufox == 'linux' else bool(os.getenv("HEADLESS_CAMOUFOX"))

    async with AsyncCamoufox(os=os_camoufox, humanize=True, headless=headless_camoufox, disable_coop=True, i_know_what_im_doing=True, window=(1280, 720)) as browser:
      page = await browser.new_page()
      await page.goto("https://solscan.io/token/BorGY4ub2Fz4RLboGxnuxWdZts7EKhUTB624AFmfCgX?activity_type=ACTIVITY_TOKEN_SWAP&page_size=10&value=100&value=#defiactivities")
      await page.wait_for_load_state('networkidle')
      await page.wait_for_timeout(5000)
      await page.mouse.click(210, 290)

      n.notify("READY=1")   # le bot est réellement prêt ici

      while True:
        if is_not_first_req: await asyncio.sleep(60)
        await asyncio.wait_for(borgy_polling(page, is_not_first_req, browser), timeout=500)
        is_not_first_req = True
        n.notify("WATCHDOG=1")
  except Exception as e:
    print(f'{datetime.datetime.now()} - An error occured : {e}')
    sys.exit(1)

asyncio.run(polling())