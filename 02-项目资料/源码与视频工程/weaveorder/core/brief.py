"""审批概览：把一次运行已获得的报价结果整理成部门审批人可直接使用的结构化产物。

设计约束（与赛题 160 方向 3 的「稳定输出」对应）：

* 只读：输入是本次运行中已经拿到的工具结果（同一批供应商候选），不重新查询、不补造字段。
* 费用复用 ``compute_trip_cost``，与引擎中的费用步骤同一口径。
* 用户明示的硬条件（路线、日期、预算）不静默放宽；不满足的行标记「需变更申请」。
* 供应商未返回的字段（退改、距离、星级等）记为「待核」，不计入「已核验无冲突」。
* 网页、报告和复制摘要都读这里生成的同一份数据。
"""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any, Dict, List, Optional

from . import policy
from .tools import compute_trip_cost

SCHEMA = "weaveorder.approval_brief.v2"

SOURCE_LABELS = {
    "flyai": "飞猪开放平台实时查询",
    "mock-catalog": "内置离线示例目录（非真实报价）",
    "catalog": "内置离线示例目录（非真实报价）",
}

BOUNDARIES = [
    "报价为查询时点的展示价估算，不锁价、不承诺库存，最终结算以供应商订单页为准。",
    "织序只记录审批结论，不下单、不付款（[APV-03]）。",
    "合规结论只覆盖下表「已核验」的字段；「待核」字段需人工确认。",
]


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def _num(value: Any) -> Optional[float]:
    try:
        if value is None or value == "":
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def _money(value: Any) -> str:
    number = _num(value)
    return "—" if number is None else f"¥{number:,.0f}"


def _local_time(value: Any) -> Optional[str]:
    """供应商时间戳（UTC）转成北京时间，便于审批人对照。"""
    if not value:
        return None
    try:
        from datetime import timedelta, timezone
        parsed = datetime.fromisoformat(str(value))
        if parsed.tzinfo is not None:
            parsed = parsed.astimezone(timezone(timedelta(hours=8)))
            return parsed.strftime("%Y-%m-%d %H:%M") + "（北京时间）"
        return parsed.strftime("%Y-%m-%d %H:%M")
    except ValueError:
        return str(value)


def _source_label(source: Any) -> str:
    return SOURCE_LABELS.get(str(source or ""), str(source or "未知来源"))


def _hour(hhmm: Any) -> Optional[int]:
    try:
        return int(str(hhmm).split(":")[0])
    except (TypeError, ValueError):
        return None


def _dicts(rows: Any, source: Any = None) -> List[dict]:
    out = [row for row in (rows or []) if isinstance(row, dict)]
    if source:
        out = [row if row.get("source") else dict(row, source=source) for row in out]
    return out


def _with_source(item: Any, source: Any) -> Any:
    if isinstance(item, dict) and source and not item.get("source"):
        return dict(item, source=source)
    return item


def _flight_view(flight: Optional[dict]) -> Optional[dict]:
    if not isinstance(flight, dict):
        return None
    return {
        "flight_no": flight.get("flight_no"),
        "airline": flight.get("airline"),
        "date": flight.get("date"),
        "depart": flight.get("depart"),
        "arrive": flight.get("arrive"),
        "price": _num(flight.get("price")),
        "stops": flight.get("stops"),
        "refundable": flight.get("refundable"),
        "source": flight.get("source"),
        "fetched_at": flight.get("fetched_at"),
        "quote_url": flight.get("quote_url") or "",
    }


def _hotel_view(hotel: Optional[dict]) -> Optional[dict]:
    if not isinstance(hotel, dict):
        return None
    estimated = bool(hotel.get("price_is_range"))
    return {
        "name": hotel.get("name"),
        "address": hotel.get("address") or "",
        "checkin": hotel.get("checkin"),
        "checkout": hotel.get("checkout"),
        "price": _num(hotel.get("price")),
        "price_lower": _num(hotel.get("price_lower")) if estimated else _num(hotel.get("price")),
        "price_display": hotel.get("price_display") or _money(hotel.get("price")),
        "estimated": estimated,
        "star": hotel.get("star"),
        "distance_km": hotel.get("distance_km"),
        "refundable": hotel.get("refundable"),
        "source": hotel.get("source"),
        "fetched_at": hotel.get("fetched_at"),
        "quote_url": hotel.get("quote_url") or "",
    }


# ---------------------------------------------------------------------------
# 逐字段政策核验：区分「通过 / 需标注 / 待核」
# ---------------------------------------------------------------------------


def field_checks(
    outbound: Optional[dict],
    inbound: Optional[dict],
    hotel: Optional[dict],
    total: Optional[float],
    budget: Optional[float],
    city: str,
) -> List[dict]:
    rules = policy.RULES
    checks: List[dict] = []

    def add(rule: str, label: str, status: str, detail: str) -> None:
        checks.append({"rule": rule, "label": label, "status": status, "detail": detail})

    for leg, flight in (("去程", outbound), ("返程", inbound)):
        if not isinstance(flight, dict):
            add("FLT-03", f"{leg}航班", "unverified", f"{leg}航班缺失")
            continue
        no = flight.get("flight_no") or ""
        price = _num(flight.get("price"))
        if price is None:
            add("FLT-03", f"{leg}单程价上限", "unverified", f"{no} 无价格字段")
        elif price > rules["flight_max"]:
            add("FLT-03", f"{leg}单程价上限", "flag", f"{no} ¥{price:.0f} > {rules['flight_max']}")
        else:
            add("FLT-03", f"{leg}单程价上限", "pass", f"{no} ¥{price:.0f} ≤ {rules['flight_max']}")
        hour = _hour(flight.get("depart"))
        if hour is None:
            add("FLT-05", f"{leg}起飞时段", "unverified", f"{no} 无起飞时间")
        elif hour < rules["red_eye_end"] or hour >= rules["red_eye_start"]:
            add("FLT-05", f"{leg}起飞时段", "flag", f"{no} {flight.get('depart')} 起飞，不在 07:00–21:00")
        else:
            add("FLT-05", f"{leg}起飞时段", "pass", f"{no} {flight.get('depart')}")
        if "stops" not in flight or flight.get("stops") is None:
            add("FLT-04", f"{leg}直飞", "unverified", f"{no} 未返回经停信息")
        elif flight.get("stops"):
            add("FLT-04", f"{leg}直飞", "flag", f"{no} 中转，需说明原因")
        else:
            add("FLT-04", f"{leg}直飞", "pass", f"{no} 直飞")
        if flight.get("refundable") is None:
            add("FLT-06", f"{leg}退改", "unverified", f"{no} 供应商未返回退改条款")
        elif flight.get("refundable") is False:
            add("FLT-06", f"{leg}退改", "flag", f"{no} 不可退改")
        else:
            add("FLT-06", f"{leg}退改", "pass", f"{no} 可退改")

    if isinstance(hotel, dict):
        name = hotel.get("name") or ""
        price = _num(hotel.get("price"))
        limit = policy.hotel_limit(city)
        basis = "（按展示区间上端估算）" if hotel.get("price_is_range") else ""
        if price is None:
            add("HTL-01", "酒店城市标准", "unverified", f"{name} 无价格字段")
        elif price > limit:
            add("HTL-01", "酒店城市标准", "flag", f"¥{price:.0f}/晚{basis} > {limit}")
        else:
            add("HTL-01", "酒店城市标准", "pass", f"¥{price:.0f}/晚{basis} ≤ {limit}")
        distance = _num(hotel.get("distance_km"))
        if distance is None:
            add("HTL-02", "距办事地点", "unverified", "未取得客户位置或距离字段，无法核验 3km 要求")
        elif distance > rules["hotel_distance_max"]:
            add("HTL-02", "距办事地点", "flag", f"{distance} km > {rules['hotel_distance_max']} km")
        else:
            add("HTL-02", "距办事地点", "pass", f"{distance} km")
        if hotel.get("refundable") is None:
            add("HTL-04", "免费取消", "unverified", "供应商未返回取消政策")
        elif hotel.get("refundable") is False:
            add("HTL-04", "免费取消", "flag", "默认房型不可免费取消")
        else:
            add("HTL-04", "免费取消", "pass", "可免费取消")
    else:
        add("HTL-01", "酒店", "unverified", "酒店缺失")

    if total is None or budget is None:
        add("APV-02", "预算", "unverified", "费用或预算缺失")
    elif total > budget:
        add("APV-02", "预算", "flag", f"{_money(total)} 超出预算 {_money(budget)} {_money(total - budget)}")
    else:
        add("APV-02", "预算", "pass", f"{_money(total)} ≤ {_money(budget)}")
    if total is not None and total > rules["approval_threshold"]:
        add("APV-01", "审批阈值", "flag", f"{_money(total)} > {rules['approval_threshold']}，需部门负责人审批")
    return checks


# ---------------------------------------------------------------------------
# 候选行：同一批供应商候选 + compute_trip_cost
# ---------------------------------------------------------------------------


def _combine(parts: List[Optional[bool]]) -> Optional[bool]:
    """任一不符 → False；任一缺失/未知 → None；全部核对一致 → True。"""
    if any(p is False for p in parts):
        return False
    if not parts or any(p is None for p in parts):
        return None
    return True


def _hard_checks(request: Any, outbound: Optional[dict], inbound: Optional[dict], hotel: Optional[dict]) -> List[dict]:
    """路线、日期逐项比对。缺航段、缺酒店或字段为空都记为「待核」，不报全通过。"""

    origin = getattr(request, "origin", "") or ""
    destination = getattr(request, "destination", "") or ""
    depart = getattr(request, "depart", "") or ""
    ret = getattr(request, "return_date", "") or ""
    nights = int(getattr(request, "nights", 1) or 0)
    need_hotel = nights > 0

    def status(cond: Optional[bool]) -> str:
        return "unverified" if cond is None else ("met" if cond else "violated")

    def same(item: Optional[dict], key: str, expected: Any) -> Optional[bool]:
        if not isinstance(item, dict):
            return None
        actual = item.get(key)
        if not actual or not expected:
            return None
        return str(actual) == str(expected)

    route_parts = [
        same(outbound, "origin", origin), same(outbound, "destination", destination),
        same(inbound, "origin", destination), same(inbound, "destination", origin),
    ]
    if need_hotel:
        route_parts.append(same(hotel, "city", destination))
    missing = [n for n, item in (("去程", outbound), ("返程", inbound)) if not isinstance(item, dict)]
    if need_hotel and not isinstance(hotel, dict):
        missing.append("酒店")
    route_ok = _combine(route_parts)

    date_parts = [same(outbound, "date", depart), same(inbound, "date", ret)]
    if need_hotel:
        date_parts += [same(hotel, "checkin", depart), same(hotel, "checkout", ret)]
    date_ok = _combine(date_parts)

    def g(item: Optional[dict], key: str) -> str:
        return str((item or {}).get(key) or "?")

    note = ("缺少" + "、".join(missing)) if missing else ""
    return [
        {
            "key": "route", "label": "路线",
            "required": f"{origin} ⇄ {destination}",
            "actual": (
                f"{g(outbound, 'origin')}→{g(outbound, 'destination')} / {g(inbound, 'origin')}→{g(inbound, 'destination')}"
                + (f"；酒店城市 {g(hotel, 'city')}" if need_hotel else "")
            ),
            "status": status(route_ok),
            "note": note,
        },
        {
            "key": "dates", "label": "日期",
            "required": f"{depart} 去 / {ret} 回",
            "actual": (
                f"航班 {g(outbound, 'date')} / {g(inbound, 'date')}"
                + (f"；入住 {g(hotel, 'checkin')}—{g(hotel, 'checkout')}" if need_hotel else "")
            ),
            "status": status(date_ok),
            "note": note,
        },
    ]


def _row(
    label: str,
    request: Any,
    outbound: Optional[dict],
    inbound: Optional[dict],
    hotel: Optional[dict],
    budget: Optional[float],
) -> Dict[str, Any]:
    nights = int(getattr(request, "nights", 1) or 1)
    city = getattr(request, "destination", "") or ""
    cost: Optional[dict] = None
    if outbound and inbound and hotel:
        prices = [_num(outbound.get("price")), _num(inbound.get("price")), _num(hotel.get("price"))]
        if None not in prices:
            cost = compute_trip_cost(
                outbound_price=prices[0], return_price=prices[1], hotel_price=prices[2],
                nights=nights, budget=budget,
            )
    total = _num((cost or {}).get("total"))
    hard = _hard_checks(request, outbound, inbound, hotel)
    if budget is not None:
        hard.append({
            "key": "budget", "label": "预算上限",
            "required": f"≤ {_money(budget)}",
            "actual": _money(total),
            "status": "unverified" if total is None else ("met" if total <= budget else "violated"),
        })
    violated = [h for h in hard if h["status"] == "violated"]
    unknown = [h for h in hard if h["status"] == "unverified"]
    if violated:
        status_label = "需变更申请（" + "、".join(h["label"] for h in violated) + "不满足）"
    elif unknown:
        status_label = "信息不足（" + "、".join(h["label"] for h in unknown) + "待核）"
    else:
        status_label = "满足硬约束"
    checks = field_checks(outbound, inbound, hotel, total, budget, city)
    hotel_view = _hotel_view(hotel)
    total_low = None
    if cost and hotel_view and hotel_view["estimated"] and hotel_view["price_lower"] is not None:
        total_low = round(
            float(cost["outbound_price"]) + float(cost["return_price"]) + hotel_view["price_lower"] * nights, 2
        )
    return {
        "label": label,
        "outbound": _flight_view(outbound),
        "inbound": _flight_view(inbound),
        "hotel": hotel_view,
        "cost": cost,
        "total": total,
        "total_low": total_low,
        "hard": hard,
        "hard_ok": not violated and not unknown,
        "status_label": status_label,
        "checks": checks,
        "flags": [c for c in checks if c["status"] == "flag" and c["rule"] != "APV-01"],
        "unverified": [c for c in checks if c["status"] == "unverified"],
    }


def _signature(row: Dict[str, Any]) -> tuple:
    return (
        (row.get("outbound") or {}).get("flight_no"),
        (row.get("inbound") or {}).get("flight_no"),
        (row.get("hotel") or {}).get("name"),
    )


def _cheapest(options: List[dict]) -> Optional[dict]:
    priced = [o for o in options if _num(o.get("price")) is not None]
    return min(priced, key=lambda o: _num(o.get("price"))) if priced else None


# ---------------------------------------------------------------------------
# 结论与审批决策规则（后端、网页、CLI 共用）
# ---------------------------------------------------------------------------

DECISIONS = {
    "approve": "批准",
    "budget_exception": "预算例外批准",
    "return": "退回修改",
    "reject": "拒绝",
}
BLOCKED_VERDICTS = {"hard_violation", "incomplete"}


def compute_verdict(
    hard: List[dict], has_cost: bool, total: Optional[float], budget: Optional[float],
    n_flag: int = 0, n_unverified: int = 0,
) -> Dict[str, Any]:
    route_date = [h for h in hard if h.get("key") in ("route", "dates")]
    violated = [h for h in route_date if h.get("status") == "violated"]
    unknown = [h for h in route_date if h.get("status") != "met"]
    over_by = None if total is None or budget is None or total <= budget else round(total - budget, 2)
    if not has_cost or total is None:
        return {"code": "incomplete", "label": "信息不足 · 无法测算", "approvable": False,
                "headline": "缺少航班或酒店报价，无法形成可审批方案；只能退回修改或拒绝。"}
    if violated:
        return {"code": "hard_violation", "label": "需变更申请", "approvable": False,
                "headline": "方案不满足" + "、".join(h["label"] for h in violated) + "，不能批准；只能退回修改或拒绝。"}
    if unknown:
        return {"code": "incomplete", "label": "信息不足 · " + "、".join(h["label"] for h in unknown) + "无法核验",
                "approvable": False,
                "headline": "、".join(h["label"] for h in unknown) + "缺少可核对字段，不能按合规方案批准；只能退回修改或拒绝。"}
    if budget is None:
        return {"code": "incomplete", "label": "信息不足 · 预算未知", "approvable": False,
                "headline": "未取得预算上限，不能判断是否超预算；只能退回修改或拒绝。"}
    if over_by:
        return {"code": "over_budget", "label": f"超预算 {_money(over_by)} · 例外待审批", "approvable": False,
                "headline": f"测算 {_money(total)}，超出预算 {_money(budget)} 共 {_money(over_by)}。"
                            "只能由审批人填写理由后按预算例外批准，否则退回修改。"}
    label = "预算内"
    if n_flag or n_unverified:
        label += f" · {n_flag} 项需标注 · {n_unverified} 项待核"
    return {"code": "within_budget", "label": label, "approvable": True,
            "headline": f"测算 {_money(total)} ≤ 预算 {_money(budget)}，剩余 {_money(budget - total)}。"}


def failed_brief(request: Any, run_id: str, error: str) -> Dict[str, Any]:
    """审批卡生成失败时的占位：结论为信息不足，禁止批准。"""
    b: Dict[str, Any] = {
        "schema": SCHEMA, "stage": "approval", "run_id": run_id,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "trip": {k: getattr(request, k, "") for k in ("origin", "destination", "depart", "return_date", "nights", "purpose", "budget")},
        "data_origin": {"label": "未知", "offline": False, "trial": False},
        "verdict": {"code": "incomplete", "label": "信息不足 · 审批卡生成失败", "approvable": False,
                    "headline": f"审批卡计算失败（{error[:120]}），不能批准；请退回修改或拒绝。"},
        "hard_constraints": [], "soft_preferences": [], "relaxations": [],
        "cost": {"lines": []}, "policy": {"checks": []},
        "review_items": [{"kind": "field", "text": "审批卡生成失败，费用与政策均未形成可审批结论。"}],
        "recommendation": {"reasons": []},
        "comparison": {"available": False, "reason": "审批卡生成失败", "pool": {}, "rows": [], "tradeoffs": []},
        "boundaries": list(BOUNDARIES), "approvals": [], "error": error,
    }
    b["summary_text"] = summary_text(b)
    return b


class DecisionError(ValueError):
    """审批决策不符合审批卡结论。"""


def check_decision(verdict_code: Optional[str], approved: bool, decision: Optional[str], note: str) -> str:
    """返回规范化的 decision；不合规时抛 DecisionError。无审批卡（legacy）时只做基本归一。"""

    decision = (decision or "").strip() or None
    if decision is not None and decision not in DECISIONS:
        raise DecisionError(f"未知审批决策 {decision}，可选：{'/'.join(DECISIONS)}")
    if not approved:
        if decision in ("approve", "budget_exception"):
            raise DecisionError("approved=false 时决策只能是 return 或 reject")
        return decision or "reject"
    if decision in ("return", "reject"):
        raise DecisionError("退回修改/拒绝必须以 approved=false 提交")
    if verdict_code is None:
        return decision or "approve"
    if verdict_code in BLOCKED_VERDICTS:
        raise DecisionError("审批卡结论为需变更申请或信息不足，不能批准；请退回修改或拒绝")
    if verdict_code == "over_budget":
        if decision != "budget_exception" or not (note or "").strip():
            raise DecisionError("超预算方案只能以 decision=budget_exception 并填写非空理由批准")
        return "budget_exception"
    if decision == "budget_exception":
        raise DecisionError("方案在预算内，无需预算例外；请用 approve")
    return "approve"


# ---------------------------------------------------------------------------
# main entry
# ---------------------------------------------------------------------------


def build_brief(
    *,
    request: Any,
    outbound_result: Optional[dict],
    inbound_result: Optional[dict],
    hotel_result: Optional[dict],
    cost: Optional[dict],
    compliance: Optional[dict],
    quote_source: str,
    run_id: str = "",
    warnings: Optional[List[str]] = None,
    approvals: Optional[List[dict]] = None,
    stage: str = "approval",
) -> Dict[str, Any]:
    """从同一次运行的工具结果构建审批概览。任何缺失都显式写入 reason，不补造。"""

    outbound_result = outbound_result if isinstance(outbound_result, dict) else {}
    inbound_result = inbound_result if isinstance(inbound_result, dict) else {}
    hotel_result = hotel_result if isinstance(hotel_result, dict) else {}
    budget = _num(getattr(request, "budget", None))
    nights = int(getattr(request, "nights", 1) or 1)

    sel_out = _with_source(outbound_result.get("best") or outbound_result.get("cheapest"), outbound_result.get("source"))
    sel_in = _with_source(inbound_result.get("best") or inbound_result.get("cheapest"), inbound_result.get("source"))
    sel_hotel = _with_source(hotel_result.get("best") or hotel_result.get("cheapest"), hotel_result.get("source"))
    recommended = _row("推荐方案", request, sel_out, sel_in, sel_hotel, budget)

    # 推荐方案的权威费用来自引擎中的 compute_trip_cost 步骤（若存在且一致）。
    if isinstance(cost, dict) and _num(cost.get("total")) is not None:
        engine_total = _num(cost.get("total"))
        if recommended["total"] is None or abs(engine_total - recommended["total"]) > 0.5:
            recommended["engine_total_mismatch"] = engine_total

    sources = sorted({
        str(r.get("source"))
        for r in (outbound_result, inbound_result, hotel_result)
        if r.get("source")
    })
    trial = any(bool(r.get("trial")) for r in (outbound_result, inbound_result, hotel_result))
    offline = all(s in ("mock-catalog", "catalog") for s in sources) if sources else quote_source != "flyai"

    # -- 费用构成 ---------------------------------------------------------
    lines: List[dict] = []
    if recommended["cost"]:
        rc = recommended["cost"]
        for item, flight in (("去程机票", recommended["outbound"]), ("返程机票", recommended["inbound"])):
            lines.append({
                "item": item,
                "ref": f"{flight.get('airline') or ''} {flight.get('flight_no') or ''}".strip(),
                "detail": f"{flight.get('date')} {flight.get('depart')}–{flight.get('arrive')}",
                "amount": flight.get("price"),
                "display_price": _money(flight.get("price")),
                "estimated": False,
                "source": flight.get("source"),
                "source_label": _source_label(flight.get("source")),
                "fetched_at": flight.get("fetched_at"),
                "quote_url": flight.get("quote_url"),
            })
        h = recommended["hotel"]
        lines.append({
            "item": "酒店住宿",
            "ref": h.get("name"),
            "detail": f"{_money(h.get('price'))}/晚 × {nights} 晚",
            "amount": rc.get("hotel_total"),
            "display_price": h.get("price_display"),
            "estimated": h.get("estimated"),
            "estimate_basis": (
                f"供应商展示 {h.get('price_display')}（数字被遮盖），按区间上端 {_money(h.get('price'))}/晚 测算；"
                f"区间下端 {_money(h.get('price_lower'))}/晚"
                if h.get("estimated") else ""
            ),
            "source": h.get("source"),
            "source_label": _source_label(h.get("source")),
            "fetched_at": h.get("fetched_at"),
            "quote_url": h.get("quote_url"),
        })
    total = recommended["total"]
    cost_block = {
        "lines": lines,
        "total": total,
        "total_low": recommended["total_low"],
        "budget": budget,
        "remaining": None if total is None or budget is None else round(budget - total, 2),
        "over_by": None if total is None or budget is None or total <= budget else round(total - budget, 2),
        "method": "compute_trip_cost(去程 + 返程 + 酒店单价 × 晚数)，与运行中的费用步骤同一函数",
    }

    # -- 待核项 -----------------------------------------------------------
    review: List[dict] = []
    if offline:
        review.append({"kind": "source", "text": "本次为内置离线示例目录数据，仅用于复现流程，不代表真实市场价。"})
    if trial:
        review.append({"kind": "source", "text": "飞猪返回为体验模式结果，展示价可能与正式账号报价不同。"})
    h = recommended.get("hotel") or {}
    if h.get("estimated"):
        review.append({
            "kind": "price",
            "text": f"酒店展示价 {h.get('price_display')} 被遮盖，预算按 {_money(h.get('price'))}/晚 保守估算；"
                    "结算价、房型与税费需在供应商页面复核。",
        })
    for check in recommended["unverified"]:
        review.append({"kind": "field", "rule": check["rule"], "text": f"{check['label']}：{check['detail']}"})
    review.append({"kind": "boundary", "text": "报价为查询时点展示价，不锁价、不承诺库存；预订前需重新确认。"})

    # -- 软偏好 / 自动放宽 -------------------------------------------------
    prefs = list(getattr(request, "preferences", []) or [])
    soft: List[dict] = []
    for pref in prefs:
        status, note = "unknown", "无对应可核验字段"
        flights = [f for f in (recommended["outbound"], recommended["inbound"]) if f]
        if "直飞" in pref and flights:
            stops = [f.get("stops") for f in flights]
            status = "met" if all(s == 0 or s is False for s in stops) else ("unknown" if None in stops else "not_met")
            note = "去返程均直飞" if status == "met" else "存在中转或经停未知"
        elif ("早" in pref) and flights:
            hours = [_hour(f.get("depart")) for f in flights]
            ok = [h_ is not None and 7 <= h_ <= 10 for h_ in hours]
            status = "met" if all(ok) else ("partial" if any(ok) else "not_met")
            note = "起飞 " + " / ".join(str(f.get("depart")) for f in flights)
        soft.append({"label": pref, "status": status, "note": note})
    relaxations = [w for w in (warnings or []) if "放宽" in str(w)]

    # -- 同批候选对照 ------------------------------------------------------
    out_opts = _dicts(outbound_result.get("options"), outbound_result.get("source"))
    in_opts = _dicts(inbound_result.get("options"), inbound_result.get("source"))
    hotel_opts = _dicts(hotel_result.get("options"), hotel_result.get("source"))
    pool_note = "与推荐方案使用同一批已获得的候选；对照不重新查询、不引入外部报价。"
    partial = any(r.get("_partial_pool") for r in (outbound_result, inbound_result, hotel_result))
    if partial:
        pool_note += "本次为归档重放：只使用归档摘要中完整可读的候选，候选池小于原始查询返回数，最低费用为该子集内最低。"
    comparison: Dict[str, Any] = {
        "available": False,
        "reason": "",
        "pool": {
            "outbound": len(out_opts), "inbound": len(in_opts), "hotel": len(hotel_opts),
            "source_label": "、".join(_source_label(s) for s in sources) or _source_label(quote_source),
            "note": pool_note,
            "partial": partial,
            "original": {
                "outbound": outbound_result.get("count_original"),
                "inbound": inbound_result.get("count_original"),
                "hotel": hotel_result.get("count_original"),
            } if partial else None,
        },
        "rows": [],
        "tradeoffs": [],
    }
    if not (out_opts and in_opts and hotel_opts):
        missing = [n for n, o in (("去程", out_opts), ("返程", in_opts), ("酒店", hotel_opts)) if not o]
        comparison["reason"] = "、".join(missing) + "候选为空，无法计算对照。"
    elif recommended["cost"] is None:
        comparison["reason"] = "推荐方案缺少可计价字段，无法计算对照。"
    else:
        lowest = _row(
            "最低费用候选", request, _cheapest(out_opts), _cheapest(in_opts), _cheapest(hotel_opts), budget
        )
        comparison["available"] = True
        comparison["same_as_recommended"] = _signature(lowest) == _signature(recommended)
        rows = [recommended] if comparison["same_as_recommended"] else [recommended, lowest]
        for row in rows:
            row["delta_vs_recommended"] = (
                None if row["total"] is None or recommended["total"] is None
                else round(row["total"] - recommended["total"], 2)
            )
        comparison["rows"] = rows
        tradeoffs: List[str] = []
        if comparison["same_as_recommended"]:
            tradeoffs.append("推荐方案即本批候选中的最低费用组合。")
            if budget is not None and lowest["total"] is not None and lowest["total"] > budget:
                tradeoffs.append(
                    f"本批候选中不存在预算内组合：最低 {_money(lowest['total'])} 仍超预算 "
                    f"{_money(lowest['total'] - budget)}，只能按预算例外审批或退回修改条件。"
                )
        else:
            saving = (recommended["total"] or 0) - (lowest["total"] or 0)
            rec_flag_rules = {(c["rule"], c["label"]) for c in recommended["flags"]}
            extra = [c for c in lowest["flags"] if (c["rule"], c["label"]) not in rec_flag_rules]
            tradeoffs.append(
                f"最低费用候选比推荐方案少 {_money(saving)}"
                + ("，但引入：" + "；".join(f"[{c['rule']}] {c['detail']}" for c in extra) if extra else "，未引入新的已核验政策标注")
                + "。"
            )
            if not extra:
                tradeoffs.append("两者差异来自起飞时段偏好、准点率或酒店评分等排序因素，审批人可选择改用最低费用候选（退回修改）。")
            if not lowest["hard_ok"]:
                tradeoffs.append(f"最低费用候选状态：{lowest['status_label']}，不可作为合规方案直接批准。")
        comparison["tradeoffs"] = tradeoffs

    # -- 结论 --------------------------------------------------------------
    hard = recommended["hard"]
    n_unverified = len(recommended["unverified"])
    n_flag = len(recommended["flags"])
    verdict = compute_verdict(hard, recommended["cost"] is not None, total, budget, n_flag, n_unverified)

    checks = recommended["checks"]
    policy_block = {
        "score": (compliance or {}).get("score"),
        "score_note": "评分仅按已核验字段计算；待核字段不计入，不代表全量合规。",
        "checked": sum(1 for c in checks if c["status"] in ("pass", "flag")),
        "passed": sum(1 for c in checks if c["status"] == "pass"),
        "flagged": n_flag,
        "unverified": n_unverified,
        "checks": checks,
        "source": "data/policy.md（示例差旅政策）",
    }

    reasons: List[str] = []
    selected_by = {r.get("selected_by") for r in (outbound_result, inbound_result, hotel_result)}
    if "budget-optimizer" in selected_by:
        reasons.append("初选组合超预算，预算优化器在同批候选中重组：有预算内组合则取综合评分最优，否则取最低总价。")
    else:
        reasons.append("航班按价格、起飞时段、经停、退改与准点综合排序选出；酒店按价格、距离、星级与取消政策排序。")
    if recommended["hard_ok"]:
        reasons.append("路线、日期、预算三项硬约束均满足。")
    if recommended["flags"]:
        reasons.append("需标注项：" + "；".join(f"[{c['rule']}] {c['detail']}" for c in recommended["flags"]))
    elif recommended["checks"]:
        reasons.append(f"已核验的 {policy_block['checked']} 项政策字段中无冲突。")

    brief: Dict[str, Any] = {
        "schema": SCHEMA,
        "stage": stage,
        "run_id": run_id,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "trip": {
            "origin": getattr(request, "origin", ""),
            "destination": getattr(request, "destination", ""),
            "depart": getattr(request, "depart", ""),
            "return_date": getattr(request, "return_date", ""),
            "nights": nights,
            "purpose": getattr(request, "purpose", ""),
            "budget": budget,
        },
        "data_origin": {
            "quote_source": quote_source,
            "sources": sources,
            "label": "、".join(_source_label(s) for s in sources) or _source_label(quote_source),
            "offline": offline,
            "trial": trial,
            "fetched_at": _local_time(next((r.get("fetched_at") for r in (outbound_result, inbound_result, hotel_result) if r.get("fetched_at")), None)),
        },
        "verdict": verdict,
        "hard_constraints": hard,
        "soft_preferences": soft,
        "relaxations": relaxations,
        "cost": cost_block,
        "policy": policy_block,
        "review_items": review,
        "recommendation": {"reasons": reasons},
        "comparison": comparison,
        "boundaries": list(BOUNDARIES),
        "approvals": list(approvals or []),
    }
    brief["summary_text"] = summary_text(brief)
    return brief


def with_approvals(brief: Dict[str, Any], approvals: List[dict]) -> Dict[str, Any]:
    """运行结束后补入审批记录并重建摘要；其余数字保持审批时的版本不变。"""

    updated = dict(brief)
    updated["approvals"] = list(approvals or [])
    updated["stage"] = "final"
    updated["summary_text"] = summary_text(updated)
    return updated


# ---------------------------------------------------------------------------
# 输出：复制摘要与报告 Markdown
# ---------------------------------------------------------------------------

_HARD_ICON = {"met": "✓", "violated": "✗", "unverified": "?"}
_APPROVAL_LABEL = {
    "approved": "已批准（人工）", "rejected": "未批准", "pending": "待审批",
    "auto-approved": "评测模拟放行（自动审批开关，非人工签字）", "timeout": "超时未批",
    "cancelled": "已取消", "blocked": "未放行（审批卡结论不允许自动批准）",
}


def approval_label(item: Dict[str, Any]) -> str:
    status = item.get("status")
    decision = item.get("decision")
    note = str(item.get("note") or "")
    if status == "approved" and item.get("channel") == "local-api-simulated":
        return "已批准（本地审批接口模拟人工确认）"
    if status == "approved" and item.get("channel") == "miniprogram-http-simulated":
        return "已批准（小程序页面逻辑经本地 HTTP 联调提交，非真机）"
    if status == "approved":
        return "预算例外批准（人工）" if decision == "budget_exception" or note.startswith("[预算例外批准]") else "已批准（人工）"
    if status == "rejected":
        if decision == "return" or note.startswith("[退回修改]"):
            return "退回修改（未批准）"
        return "拒绝（未批准）"
    return _APPROVAL_LABEL.get(status, str(status))


def is_human_approved(item: Dict[str, Any]) -> bool:
    return item.get("status") == "approved"


def _flight_text(f: Optional[dict]) -> str:
    if not f:
        return "—"
    return f"{f.get('flight_no')} {f.get('date')} {f.get('depart')} {_money(f.get('price'))}"


def _hotel_text(h: Optional[dict], nights: int) -> str:
    if not h:
        return "—"
    price = (
        f"展示 {h.get('price_display')}，按 {_money(h.get('price'))}/晚估算"
        if h.get("estimated") else f"{_money(h.get('price'))}/晚"
    )
    return f"{h.get('name')}（{price}）× {nights} 晚"


def _cell(value: Any) -> str:
    return str(value if value is not None else "").replace("|", "/").replace("\n", " ")


def summary_text(brief: Dict[str, Any]) -> str:
    trip = brief.get("trip") or {}
    verdict = brief.get("verdict") or {}
    cost = brief.get("cost") or {}
    pol = brief.get("policy") or {}
    comp = brief.get("comparison") or {}
    rows = comp.get("rows") or []
    rec = rows[0] if rows else {}
    nights = int(trip.get("nights") or 1)
    lines = [
        f"【差旅审批申请】路线 {trip.get('origin')}⇄{trip.get('destination')}"
        + (f" · 事由 {trip.get('purpose')}" if trip.get("purpose") else ""),
        f"行程：{trip.get('depart')} 至 {trip.get('return_date')}（{nights} 晚）",
        f"预算结论：{verdict.get('label')}。{verdict.get('headline')}",
        "硬约束：" + "  ".join(
            f"{h.get('label')}{_HARD_ICON.get(h.get('status'), '?')}" for h in brief.get("hard_constraints") or []
        ),
    ]
    if rec:
        lines.append(
            f"方案：去程 {_flight_text(rec.get('outbound'))}；返程 {_flight_text(rec.get('inbound'))}；"
            f"住宿 {_hotel_text(rec.get('hotel'), nights)}"
        )
    if cost.get("total") is not None:
        if cost.get("total_low"):
            lines.append(
                f"费用测算：预算按上限 {_money(cost.get('total'))} 计（酒店遮盖价取展示区间上端；按区间下端约 "
                f"{_money(cost.get('total_low'))}），口径：机票展示价 + 酒店单价 × 晚数；非结算价"
            )
        else:
            lines.append(f"费用测算：{_money(cost.get('total'))}，口径：机票展示价 + 酒店单价 × 晚数；非结算价")
    origin = brief.get("data_origin") or {}
    lines.append(
        f"报价来源：{origin.get('label')}{'（体验模式）' if origin.get('trial') else ''}"
        + (f"，查询时间 {origin.get('fetched_at')}" if origin.get("fetched_at") else "")
    )
    lines.append(
        f"政策（示例政策）：{policy_scope_text(pol)}"
    )
    if comp.get("available"):
        lines.append("同批对照：" + " ".join(comp.get("tradeoffs") or []))
    elif comp.get("reason"):
        lines.append("同批对照：" + comp["reason"])
    review = [r["text"] for r in brief.get("review_items") or [] if r.get("kind") != "boundary"]
    if review:
        lines.append("待复核：" + "；".join(t.rstrip("。") for t in review) + "。")
    for item in brief.get("approvals") or []:
        label = approval_label(item)
        note = f"，备注：{item.get('note')}" if item.get("note") else ""
        lines.append(f"审批记录：{label}（{item.get('created_at')}，{item.get('approval_id')}）{note}")
    lines.append("边界：仅报价估算与内部审批，不下单、不锁价、不承诺库存。")
    if brief.get("run_id"):
        lines.append(f"运行 ID：{brief['run_id']}（报告与 Trace 可据此复核）")
    return "\n".join(lines)


def brief_markdown(brief: Dict[str, Any]) -> str:
    if not isinstance(brief, dict) or not brief:
        return ""
    trip = brief.get("trip") or {}
    nights = int(trip.get("nights") or 1)
    verdict = brief.get("verdict") or {}
    out: List[str] = ["## 审批概览", ""]
    out.append(f"**{verdict.get('label')}** — {verdict.get('headline')}")
    out.append("")
    out.append("| 硬约束 | 要求 | 方案 | 状态 |")
    out.append("|---|---|---|---|")
    for h in brief.get("hard_constraints") or []:
        out.append(f"| {_cell(h['label'])} | {_cell(h['required'])} | {_cell(h['actual'])} | {_HARD_ICON.get(h['status'], '?')} |")
    out.append("")
    cost = brief.get("cost") or {}
    if cost.get("lines"):
        out.append("| 费用项 | 对象 | 展示价 | 计入金额 | 来源 |")
        out.append("|---|---|---|---|---|")
        for line in cost["lines"]:
            est = "（估算）" if line.get("estimated") else ""
            out.append(
                f"| {_cell(line['item'])} | {_cell(line.get('ref'))} | {_cell(line.get('display_price'))} | "
                f"{_money(line.get('amount'))}{est} | {_cell(line.get('source_label'))} |"
            )
        out.append(f"| **合计** | | | **{_money(cost.get('total'))}** | {cost.get('method')} |")
        out.append("")
        for line in cost["lines"]:
            if line.get("estimate_basis"):
                out.append(f"- 估算口径：{line['estimate_basis']}")
    pol = brief.get("policy") or {}
    out.append(f"- 政策核验（示例政策）：{policy_scope_text(pol)}。{pol.get('score_note')}")
    out.append("")
    comp = brief.get("comparison") or {}
    out.append("### 同批候选对照")
    out.append("")
    pool = comp.get("pool") or {}
    out.append(f"候选池：{pool_text(pool)}，来源 {pool.get('source_label')}。{pool.get('note')}")
    out.append("")
    if comp.get("available"):
        out.append("| 方案 | 去程 | 返程 | 住宿 | 测算 | 差额 | 状态 | 需标注 | 待核 |")
        out.append("|---|---|---|---|---|---|---|---|---|")
        for row in comp.get("rows") or []:
            delta = row.get("delta_vs_recommended")
            out.append(
                f"| {row['label']} | {_cell(_flight_text(row.get('outbound')))} | {_cell(_flight_text(row.get('inbound')))} | "
                f"{_cell(_hotel_text(row.get('hotel'), nights))} | {_money(row.get('total'))} | "
                f"{'—' if not delta else ('+' if delta > 0 else '−') + _money(abs(delta))} | {row['status_label']} | "
                f"{len(row.get('flags') or [])} | {len(row.get('unverified') or [])} |"
            )
        out.append("")
        for t in comp.get("tradeoffs") or []:
            out.append(f"- {t}")
    else:
        out.append(f"- 未计算对照：{comp.get('reason')}")
    out.append("")
    review = brief.get("review_items") or []
    if review:
        out.append("### 待复核")
        out.append("")
        for r in review:
            out.append(f"- {r['text']}")
        out.append("")
    if brief.get("relaxations"):
        out.append("### 软偏好放宽")
        out.append("")
        for r in brief["relaxations"]:
            out.append(f"- {r}")
        out.append("")
    approvals = brief.get("approvals") or []
    if approvals:
        out.append("### 审批记录")
        out.append("")
        for item in approvals:
            label = approval_label(item)
            out.append(
                f"- {label} · {item.get('approval_id')} · {item.get('created_at')}"
                + (f" · 备注：{item.get('note')}" if item.get("note") else "")
            )
        out.append("")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# 统一措辞：网页、报告、摘要共用
# ---------------------------------------------------------------------------


def policy_scope_text(pol: Dict[str, Any]) -> str:
    return (
        f"已核验 {pol.get('checked', 0)} 项（通过 {pol.get('passed', 0)}、需标注 {pol.get('flagged', 0)}），"
        f"待核 {pol.get('unverified', 0)} 项（供应商未返回或无法核验，不计入已核验）"
    )


def pool_text(pool: Dict[str, Any]) -> str:
    original = pool.get("original") or {}

    def one(key: str, label: str) -> str:
        n = pool.get(key)
        o = original.get(key)
        return f"{label} {n}/{o}" if o else f"{label} {n}"

    text = "、".join(one(k, l) for k, l in (("outbound", "去程"), ("inbound", "返程"), ("hotel", "酒店")))
    if original:
        text += "（可读候选/原查询返回数，部分候选池）"
    return text


def narrative_from_brief(brief: Dict[str, Any]) -> str:
    """用审批卡同一份事实生成摘要；模型摘要与事实冲突或无模型时使用。"""

    trip = brief.get("trip") or {}
    verdict = brief.get("verdict") or {}
    cost = brief.get("cost") or {}
    pol = brief.get("policy") or {}
    comp = brief.get("comparison") or {}
    rows = comp.get("rows") or []
    rec = rows[0] if rows else {}
    nights = int(trip.get("nights") or 1)
    origin = brief.get("data_origin") or {}
    lines = ["## 结论"]
    lines.append(
        f"- 路线 {trip.get('origin')}⇄{trip.get('destination')}，事由 {trip.get('purpose') or '未注明'}，"
        f"{trip.get('depart')} 至 {trip.get('return_date')}（{nights} 晚）。"
    )
    lines.append(f"- 预算结论：{verdict.get('label')}。{verdict.get('headline')}")
    if cost.get("total_low"):
        lines.append(
            f"- 测算按酒店展示区间上端计为 {_money(cost.get('total'))}，按区间下端约 {_money(cost.get('total_low'))}；"
            "均为查询时点展示价，不是结算价。"
        )
    approvals = brief.get("approvals") or []
    if approvals:
        lines.append("- 审批记录：" + "；".join(approval_label(a) for a in approvals) + "。")
    else:
        lines.append("- 审批记录：尚未完成人工审批。")
    lines += ["", "## 关键决策"]
    if rec:
        lines.append(f"- 去程 {_flight_text(rec.get('outbound'))}；返程 {_flight_text(rec.get('inbound'))}。")
        lines.append(f"- 住宿 {_hotel_text(rec.get('hotel'), nights)}。")
    lines.append(f"- 报价来源：{origin.get('label')}{'（体验模式）' if origin.get('trial') else ''}。")
    for t in (comp.get("tradeoffs") or [])[:2]:
        lines.append(f"- {t}")
    lines += ["", "## 风险与建议"]
    lines.append(f"- 政策：{policy_scope_text(pol)}；评分不代表全量合规。")
    for r in [r for r in brief.get("review_items") or [] if r.get("kind") != "boundary"][:4]:
        lines.append(f"- {r['text']}")
    lines.append("- 仅报价估算与内部审批，不下单、不锁价、不承诺库存。")
    return "\n".join(lines)


_FULL_COMPLIANCE = re.compile(
    r"(合规[^。\n]{0,10}100|100\s*分|满分|完全合规|全部合规|全面合规|无(?:任何)?(?:政策)?(?:警告|告警|违规|风险项)|"
    r"未发现(?:任何)?(?:政策)?(?:冲突|问题)|无需(?:额外)?(?:人工)?(?:审批|干预|复核))"
)


def narrative_conflicts(text: str, brief: Dict[str, Any]) -> List[str]:
    """确定性检查模型摘要是否与审批卡事实矛盾。"""

    issues: List[str] = []
    if not text or not isinstance(brief, dict):
        return issues
    pol = brief.get("policy") or {}
    if (pol.get("unverified") or 0) > 0 or (pol.get("flagged") or 0) > 0:
        hits = list(dict.fromkeys(m.group(0) for m in _FULL_COMPLIANCE.finditer(text)))
        if hits:
            issues.append("摘要写「" + "」「".join(hits) + "」，但审批卡有需标注/待核项")
    rows = (brief.get("comparison") or {}).get("rows") or []
    hotel = (rows[0] if rows else {}).get("hotel") or {}
    if hotel.get("estimated") and hotel.get("price") is not None:
        price = f"{float(hotel['price']):.0f}"
        for sentence in re.split(r"[。\n；;]", text):
            if price in sentence and not any(k in sentence for k in ("估", "展示", "区间", "上端", "遮盖")):
                issues.append(f"摘要把酒店 ¥{price} 写成确定价，实为遮盖价估算")
                break
    approvals = brief.get("approvals") or []
    if any(a.get("status") == "approved" for a in approvals) and "自动批准" in text:
        issues.append("摘要写「自动批准」，实际为人工审批")
    if any(a.get("status") == "auto-approved" for a in approvals) and re.search(r"人工(?:已)?批准|已获人工", text):
        issues.append("摘要写人工批准，实际为评测/演示开关自动放行")
    if (brief.get("verdict") or {}).get("code") == "over_budget" and re.search(r"预算内|未超(?:出)?预算|低于预算", text):
        issues.append("摘要写预算内，实际超预算")
    return issues


def upgrade_brief(brief: Dict[str, Any]) -> Dict[str, Any]:
    """旧版本运行中保存的审批卡：保留候选、费用、来源与池大小，只按当前规则重算结论与措辞。"""

    b = dict(brief)
    rows = (b.get("comparison") or {}).get("rows") or []
    rec = rows[0] if rows else {}
    pol = b.get("policy") or {}
    cost = b.get("cost") or {}
    b["verdict"] = compute_verdict(
        b.get("hard_constraints") or [], cost.get("total") is not None, _num(cost.get("total")),
        _num(cost.get("budget")), int(pol.get("flagged") or 0), int(pol.get("unverified") or 0),
    )
    for row in rows:
        row.setdefault("hard_ok", all(h.get("status") == "met" for h in row.get("hard") or []))
    b["boundaries"] = list(BOUNDARIES)
    b["schema"] = SCHEMA
    b["upgraded_from"] = brief.get("schema")
    b["summary_text"] = summary_text(b)
    _ = rec
    return b


__all__ = ["compute_verdict", "check_decision", "DecisionError", "DECISIONS", "approval_label",
           "narrative_from_brief", "narrative_conflicts", "upgrade_brief", "policy_scope_text", "pool_text",
           "build_brief", "with_approvals", "summary_text", "brief_markdown", "field_checks", "SCHEMA"]
