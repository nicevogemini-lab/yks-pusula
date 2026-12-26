"""Uygulamayı uyanık tutan bekçi (Neon Free kotası için kapalı).

GitHub Actions ``.github/workflows/uyanik.yml`` 20 dakikada bir sağlık
kontrolü yapar. Neon 5 dakika hareketsizlikten sonra scale-to-zero olduğu
için uygulama içinden ek ping atılmamalı: 5-10 dakikalık aralıklar
100 CU-saat/ay Free kotasını tüketir ve veritabanını durdurur.
"""
from __future__ import annotations

import asyncio
import os
from datetime import datetime, timezone

import httpx

PENCERE_BAS_SAAT = 2  # UTC
PENCERE_SON_SAAT = 22  # UTC, dahil
DONGU_SN = 10 * 60
ISTEK_SN = 40


def pencere_acik(an: datetime | None = None) -> bool:
    """Uyanık kalınacak saat aralığında mıyız?"""
    saat = (an or datetime.now(timezone.utc)).hour
    return PENCERE_BAS_SAAT <= saat <= PENCERE_SON_SAAT


def hedef_adres() -> str:
    """Kendi genel adresimiz; bulutta değilsek boş döner."""
    return (os.getenv("PUSULA_CANLI_URL") or os.getenv("RENDER_EXTERNAL_URL") or "").rstrip("/")


async def _dongu(hedef: str) -> None:
    adres = f"{hedef}/api/saglik"
    async with httpx.AsyncClient(timeout=ISTEK_SN) as istemci:
        while True:
            await asyncio.sleep(DONGU_SN)
            if not pencere_acik():
                continue
            try:
                await istemci.get(adres)
            except Exception:  # ağ hatası bekçiyi durdurmamalı
                pass


def basla() -> asyncio.Task | None:
    """Uyanık tutma bekçisi kapalı: Neon Free kotasını (100 CU-saat/ay) korur.

    Uyanık tutma işi GitHub Actions ``.github/workflows/uyanik.yml`` içinde
    20 dakikada bir yapılır; Neon 5 dk hareketsizlikte scale-to-zero olduğu
    için aralık 20 dk olunca aylık compute tüketimi kotanın altında kalır.
    """
    return None
