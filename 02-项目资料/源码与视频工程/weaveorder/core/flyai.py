"""只读飞猪报价适配。运行时调用已安装的官方 CLI。"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from datetime import date, datetime, timezone
from decimal import Decimal
from urllib.parse import urlsplit

from . import catalog

SOURCE = "flyai"
TIMEOUT = 18
_CABINS = {"economy": "经济舱", "business": "公务舱", "first": "头等舱"}


def executable() -> str | None:
    return shutil.which(os.environ.get("WEAVE_FLYAI_BIN") or "flyai")


def _city(text: str) -> str:
    name = text.strip()
    if not re.fullmatch(r"[\w\u4e00-\u9fff][\w .'()·\u4e00-\u9fff-]{0,49}", name):
        raise ValueError("请输入有效的城市名称")
    return catalog.CITY_ALIASES.get(name, name.removesuffix("市"))


def _day(text: str) -> date:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        raise ValueError("报价日期必须为 YYYY-MM-DD")
    return date.fromisoformat(text)


def _search(*args: str) -> tuple[list[dict], str, bool]:
    command = executable()
    if not command:
        raise RuntimeError("飞猪报价未配置，请安装 FlyAI CLI 或设置 WEAVE_FLYAI_BIN")
    # 供应商进程只接收其运行所需的环境，书生密钥留在父进程。
    env = {
        key: val for key, val in os.environ.items()
        if key in {
            "PATH", "HOME", "TMPDIR", "LANG", "LC_ALL", "SSL_CERT_FILE",
            "HTTPS_PROXY", "HTTP_PROXY", "NO_PROXY", "https_proxy", "http_proxy", "no_proxy",
            "FLYAI_API_KEY",
        }
    }
    try:
        reply = subprocess.run(
            [command, *args], capture_output=True, encoding="utf-8",
            check=True, timeout=TIMEOUT, env=env,
        )
        payload = json.loads(reply.stdout)
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError("飞猪报价查询超时") from exc
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        raise RuntimeError("飞猪报价查询失败，请检查网络及供应商额度") from exc
    if not isinstance(payload, dict) or payload.get("status") != 0:
        raise RuntimeError("飞猪未返回有效报价，请检查供应商服务状态")
    data = payload.get("data") or {}
    rows = data.get("itemList") if isinstance(data, dict) else None
    if not isinstance(rows, list):
        raise RuntimeError("飞猪报价响应缺少商品列表")
    return (
        [row for row in rows if isinstance(row, dict)],
        datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "体验模式" in str(payload.get("systemMessage") or ""),
    )


def _amount(text: object) -> float | None:
    value = str(text or "").strip().replace(",", "").lstrip("¥￥")
    if not re.fullmatch(r"\d{1,7}(?:\.\d{1,2})?", value):
        return None
    amount = float(Decimal(value))
    return amount if amount > 0 else None


def _hotel_price(text: object) -> tuple[float, float] | None:
    amount = _amount(text)
    if amount is not None:
        return amount, amount
    masked = re.fullmatch(r"[¥￥]?(\d{1,4})([xX]{1,3})", str(text or "").strip())
    if not masked:
        return None
    prefix, digits = masked.groups()
    return float(prefix + "0" * len(digits)), float(prefix + "9" * len(digits))


def quote_url(text: object) -> str:
    url = str(text or "")
    try:
        parts = urlsplit(url)
    except ValueError:
        return ""
    if parts.scheme == "https" and parts.netloc == "router.feizhu.com":
        return url
    return ""


def _flight(
    item: dict, origin: str, destination: str, day: date, cabin: str, fetched_at: str
) -> dict | None:
    journeys = item.get("journeys")
    if not isinstance(journeys, list) or len(journeys) != 1 or not isinstance(journeys[0], dict):
        return None
    segments = journeys[0].get("segments")
    if not isinstance(segments, list) or not segments or not all(isinstance(s, dict) for s in segments):
        return None
    first, last = segments[0], segments[-1]
    if origin.upper() not in (first.get("depCityName"), first.get("depCityCode"), first.get("depStationCode")):
        return None
    if destination.upper() not in (last.get("arrCityName"), last.get("arrCityCode"), last.get("arrStationCode")):
        return None
    price = _amount(item.get("ticketPrice"))
    numbers = [str(s.get("marketingTransportNo") or "") for s in segments]
    if price is None or not all(numbers) or any(s.get("seatClassName") != _CABINS[cabin] for s in segments):
        return None
    try:
        dep = datetime.fromisoformat(first["depDateTime"])
        arr = datetime.fromisoformat(last["arrDateTime"])
    except (ValueError, KeyError, TypeError):
        return None
    if dep.date() != day:
        return None
    # 对源中未给出的准点率和退改条款保留未知，不补全。
    return {
        "origin": origin, "destination": destination, "date": day.isoformat(),
        "flight_no": " / ".join(numbers), "airline": first.get("marketingTransportName") or "",
        "depart": dep.strftime("%H:%M"), "arrive": arr.strftime("%H:%M"),
        "depart_airport": first.get("depStationName") or "", "arrive_airport": last.get("arrStationName") or "",
        "arrive_next_day": arr.date() > dep.date(), "stops": len(segments) - 1 or bool(first.get("stopInfos")),
        "cabin": _CABINS[cabin], "price": price, "currency": "CNY",
        "source": SOURCE, "fetched_at": fetched_at, "quote_url": quote_url(item.get("jumpUrl")),
    }


def search_flights(
    origin: str, destination: str, date: str,
    max_price: int | None = None, depart_after: str | None = None,
    depart_before: str | None = None, direct_only: bool = False, cabin: str = "economy",
) -> dict:
    origin, destination, day = _city(origin), _city(destination), _day(date)
    if cabin not in _CABINS:
        raise ValueError("飞猪报价只支持经济舱、公务舱和头等舱")
    for bound in (depart_after, depart_before):
        if bound:
            datetime.strptime(bound, "%H:%M")
            if not re.fullmatch(r"\d{2}:\d{2}", bound):
                raise ValueError("时间筛选必须为 HH:MM")
    args = [
        "search-flight", "--origin", origin, "--destination", destination,
        "--dep-date", day.isoformat(), "--seat-class-name", cabin, "--sort-type", "3",
    ]
    if direct_only:
        args += ["--journey-type", "1"]
    if max_price is not None and max_price > 0:
        args += ["--max-price", str(max_price)]
    raw, fetched_at, trial = _search(*args)
    rows = [
        row for item in raw
        if (row := _flight(item, origin, destination, day, cabin, fetched_at)) is not None
    ]
    options = sorted(
        (row for row in rows if (max_price is None or row["price"] <= max_price)
         and (not depart_after or row["depart"] >= depart_after)
         and (not depart_before or row["depart"] <= depart_before)
         and (not direct_only or not row["stops"])),
        key=lambda row: (row["price"], row["depart"]),
    )[:12]
    return {
        "origin": origin, "destination": destination, "date": date,
        "options": options, "count": len(options), "total_before_filter": len(rows),
        "cheapest": options[0] if options else None,
        "best": min(options, key=catalog.flight_score) if options else None,
        "source": SOURCE, "fetched_at": fetched_at, "trial": trial,
        "notes": "飞猪实时查询返回的展示报价；库存、税费和退改条款以供应商订单页为准。",
    }


def search_hotels(
    city: str, checkin: str, checkout: str, max_price: int | None = None,
    min_star: int | None = None, max_distance_km: float | None = None,
) -> dict:
    city = _city(city)
    nights = (_day(checkout) - _day(checkin)).days
    if nights <= 0:
        raise ValueError("退房日期必须晚于入住日期")
    args = [
        "search-hotel", "--dest-name", city, "--check-in-date", checkin,
        "--check-out-date", checkout, "--sort", "rate_desc", "--hotel-types", "hotel",
    ]
    if min_star is not None:
        if not 1 <= min_star <= 5:
            raise ValueError("星级必须为 1 至 5")
        args += ["--hotel-stars", ",".join(str(n) for n in range(min_star, 6))]
    if max_price is not None and max_price > 0:
        args += ["--max-price", str(max_price)]
    raw, fetched_at, trial = _search(*args)
    options = []
    for item in raw:
        price = _hotel_price(item.get("price"))
        name = str(item.get("name") or "").strip()
        if not price or not name or (max_price is not None and price[1] > max_price):
            continue
        # 没有客户位置，距离限制无法核验；要求距离的搜索明确返回空结果。
        if max_distance_km is not None:
            continue
        low, high = price
        star_label = str(item.get("star") or "")
        match = re.fullmatch(r"([1-5])(?:星(?:级)?)?", star_label)
        star = int(match[1]) if match else None
        if min_star is not None and (star is None or star < min_star):
            continue
        row = {
            "name": name, "city": city, "address": item.get("address") or "",
            "checkin": checkin, "checkout": checkout, "nights": nights,
            "price": high, "total": round(high * nights, 2), "price_lower": low,
            "price_display": str(item["price"]), "price_is_range": low != high,
            "star_label": star_label, "currency": "CNY", "source": SOURCE,
            "fetched_at": fetched_at, "quote_url": quote_url(item.get("detailUrl")),
        }
        if star is not None:
            row["star"] = star
        options.append(row)
    options = sorted(options, key=lambda row: row["price"])[:10]
    notes = "飞猪酒店展示价；遮盖数字按展示区间上端估算，房型、税费及结算价待复核。"
    if max_distance_km is not None:
        notes += "未取得可核验的客户位置，无法筛选距离。"
    return {
        "city": city, "checkin": checkin, "checkout": checkout, "nights": nights,
        "options": options, "count": len(options),
        "cheapest": options[0] if options else None, "best": options[0] if options else None,
        "source": SOURCE, "fetched_at": fetched_at, "trial": trial, "notes": notes,
    }
