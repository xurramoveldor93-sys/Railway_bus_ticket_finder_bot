async def _launch(self):
    self._cdp = False
    cdp_url = os.environ.get("CHROME_CDP_URL", "").strip()
    
    if cdp_url:
        try:
            self._pw = self._pw or await async_playwright().start()
            # CDP orqali ulanish
            browser = await self._pw.chromium.connect_over_cdp(cdp_url)
            self._cdp = True
            self.name = "chrome-cdp"
            log.info("✓ Chrome CDP'ga ulandi: %s", cdp_url)
            return browser
        except Exception as e:
            log.warning("✗ Chrome CDP'ga ulanilmadi: %s", (str(e) or repr(e)).splitlines()[0])
            log.info("Oddiy brauzer ochiladi...")
    
    # CDP yo'q yoki ulanmadi: oddiy brauzer ochish
    errors = []
    for attempt in range(2):
        errors.clear()
        for channel in self._channels():
            try:
                self._pw = self._pw or await async_playwright().start()
                browser = await self._pw.chromium.launch(
                    channel=channel, 
                    headless=not self.window, 
                    slow_mo=250 if self.window else 0,
                    args=["--blink-settings=imagesEnabled=false", *(LIGHT_ARGS if self.light else [])]
                )
                self.name = channel or "chromium"
                log.info("✓ Brauzer ishga tushdi: %s %s", self.name, browser.version)
                if self.light:
                    _step_back()
                return browser
            except Exception as e:
                errors.append(f"{channel or 'chromium'}: {(str(e) or repr(e)).splitlines()[0]}")
        
        if attempt:
            break
        
        if all("not found" in e or "doesn't exist" in e for e in errors):
            log.warning("Brauzer topilmadi, Chromium yuklanyapti...")
            await asyncio.to_thread(subprocess.run, [sys.executable, "-m", "playwright", "install", "chromium"])
        else:
            log.warning("Brauzer ochilmadi, qayta urinaman: %s", errors[0])
            await self._stop()
    
    raise SiteError("x_browser", "; ".join(errors))