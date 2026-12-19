from typing import Any

from fastapi import APIRouter, Query


router = APIRouter()

SAMPLE_PROPERTIES: list[dict[str, Any]] = [
    {
        "id": 1,
        "type": "فروش",
        "title": "خانه میرزایی منطقه ۱۰",
        "price": "۲۵۰۰۰۰",
        "size": "۱۸۰ متر",
        "address": "شهید مظلوم اردبیلی",
        "rooms": 4,
        "image": "https://example.com/house1.jpg",
        "city": "Kabul",
    },
    {
        "id": 2,
        "type": "کرایه",
        "title": "آپارتمان گروهی کابل",
        "price": "۱۵۰۰۰",
        "size": "۹۰ متر",
        "address": "شهید سلمان",
        "rooms": 2,
        "image": "https://example.com/apt1.jpg",
        "city": "Kabul",
    },
    {
        "id": 3,
        "type": "شراکت‌آباد",
        "title": "خانه شراکت‌آباد بازار",
        "price": "۱۰۰۰۰",
        "size": "۱۴۰ متر",
        "address": "شهید امیری",
        "rooms": 3,
        "image": "https://example.com/part1.jpg",
        "city": "Kabul",
    },
    {
        "id": 4,
        "type": "فروش",
        "title": "خانه فروشی ۱۴ حصار",
        "price": "۳۵۰۰۰۰",
        "size": "۲۲۰ متر",
        "address": "شهید مزار شریف",
        "rooms": 5,
        "image": "https://example.com/house2.jpg",
        "city": "Kabul",
    },
    {
        "id": 5,
        "type": "کرایه",
        "title": "آپارتمان کرایه‌گیری نجفی",
        "price": "۱۸۰۰۰",
        "size": "۱۰۰ متر",
        "address": "شهید نجفی",
        "rooms": 3,
        "image": "https://example.com/apt2.jpg",
        "city": "Kabul",
    },
]


@router.get("/search")
async def search_properties(
    city: str = Query(default="Kabul", min_length=1, max_length=80),
    property_type: str = Query(default="all", min_length=1, max_length=50),
) -> dict[str, Any]:
    matches = [
        property_
        for property_ in SAMPLE_PROPERTIES
        if property_["city"].casefold() == city.casefold()
        and (
            property_type.casefold() == "all"
            or property_["type"].casefold() == property_type.casefold()
        )
    ]
    return {
        "status": "success",
        "city": city,
        "total_found": len(matches),
        "properties": matches,
    }
