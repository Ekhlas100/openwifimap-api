import ipaddress
from typing import Literal

import httpx
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel


router = APIRouter()


class IPInfo(BaseModel):
    status: Literal["found", "not_found"]
    message: str | None = None
    ip: str | None = None
    city: str | None = None
    region: str | None = None
    country: str | None = None
    country_code: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    timezone: str | None = None
    is_kabul: bool = False
    is_afghanistan: bool = False


@router.get("/ip", response_model=IPInfo)
async def get_current_ip_info(request: Request) -> IPInfo:
    client = request.client
    try:
        client_ip = ipaddress.ip_address(client.host) if client else None
    except ValueError:
        client_ip = None

    if client_ip is None or not client_ip.is_global:
        return IPInfo(
            status="not_found",
            message="IP عمومی قابل مکان‌یابی نیست",
        )

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"https://ipwho.is/{client_ip}")
            response.raise_for_status()
            data = response.json()
    except (httpx.RequestError, httpx.HTTPStatusError, ValueError) as exc:
        raise HTTPException(
            status_code=502,
            detail="سرویس مکان‌یابی IP در دسترس نیست",
        ) from exc

    if not isinstance(data, dict) or data.get("success") is not True:
        raise HTTPException(
            status_code=502,
            detail="پاسخ سرویس مکان‌یابی IP معتبر نیست",
        )

    is_afghanistan = data.get("country_code") == "AF"
    is_kabul = data.get("city") == "Kabul" and is_afghanistan
    if not is_kabul:
        return IPInfo(
            status="not_found",
            message="این IP در کابل یا افغانستان نیست",
        )

    timezone = data.get("timezone")
    if isinstance(timezone, dict):
        timezone = timezone.get("id")

    return IPInfo(
        status="found",
        ip=str(client_ip),
        city="Kabul",
        region=data.get("region", "Kabul Province"),
        country=data.get("country", "Afghanistan"),
        country_code="AF",
        latitude=data.get("latitude"),
        longitude=data.get("longitude"),
        timezone=timezone,
        is_kabul=True,
        is_afghanistan=True,
    )
