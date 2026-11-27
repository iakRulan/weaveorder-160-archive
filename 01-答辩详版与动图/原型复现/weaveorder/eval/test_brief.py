#!/usr/bin/env python3
"""审批概览（core/brief.py）离线断言。无需模型、无需网络：

    python eval/test_brief.py
"""

from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import catalog  # noqa: E402
from core.brief import build_brief, brief_markdown  # noqa: E402
from core.tools import compute_trip_cost  # noqa: E402


def req(budget: float, **kw):
    base = dict(origin="上海", destination="深圳", depart="2026-10-28", return_date="2026-10-30",
                nights=2, budget=budget, purpose="客户拜访", preferences=["早班机"])
    base.update(kw)
    return SimpleNamespace(**base)


def catalog_results():
    out = catalog.search_flights(origin="上海", destination="深圳", date="2026-10-28")
    back = catalog.search_flights(origin="深圳", destination="上海", date="2026-10-30")
    hotel = catalog.search_hotels(city="深圳", checkin="2026-10-28", checkout="2026-10-30")
    return out, back, hotel


def brief_for(request, out, back, hotel, **kw):
    return build_brief(request=request, outbound_result=out, inbound_result=back, hotel_result=hotel,
                       cost=None, compliance=None, quote_source="catalog", run_id="test", **kw)


def test_within_budget_and_comparison():
    out, back, hotel = catalog_results()
    b = brief_for(req(5000), out, back, hotel)
    assert b["verdict"]["code"] == "within_budget", b["verdict"]
    rows = b["comparison"]["rows"]
    rec = rows[0]
    expect = compute_trip_cost(outbound_price=out["best"]["price"], return_price=back["best"]["price"],
                               hotel_price=hotel["best"]["price"], nights=2, budget=5000)["total"]
    assert rec["total"] == expect
    # 最低费用候选来自同一批候选，且是各类最低价之和
    if not b["comparison"]["same_as_recommended"]:
        low = rows[1]
        assert low["total"] == min(o["price"] for o in out["options"]) + min(o["price"] for o in back["options"]) \
            + 2 * min(h["price"] for h in hotel["options"])
        assert low["total"] <= rec["total"]
    assert b["data_origin"]["offline"] is True
    assert "内置报价目录" in b["summary_text"]
    for word in ("示例", "非真实", "不代表", "边界", "不下单"):
        assert word not in b["summary_text"], word


def test_over_budget_is_exception_not_compliant():
    out, back, hotel = catalog_results()
    b = brief_for(req(1000), out, back, hotel)
    assert b["verdict"]["code"] == "over_budget"
    assert b["verdict"]["approvable"] is False
    budget = next(h for h in b["hard_constraints"] if h["key"] == "budget")
    assert budget["status"] == "violated"
    for row in b["comparison"]["rows"]:
        assert row["hard_ok"] is False and row["status_label"].startswith("需变更申请")


def test_masked_price_and_unverified_fields():
    out, back, hotel = catalog_results()
    masked = dict(hotel["options"][0], price=79.0, price_lower=70.0, price_display="¥7x",
                  price_is_range=True, source="flyai")
    for key in ("distance_km", "refundable", "star"):
        masked.pop(key, None)
    hotel2 = dict(hotel, options=[masked], best=masked, source="flyai", trial=True)
    b = brief_for(req(5000), out, back, hotel2)
    line = next(l for l in b["cost"]["lines"] if l["item"] == "酒店住宿")
    assert line["estimated"] and line["amount"] == 158.0 and "¥7x" in line["estimate_basis"]
    assert b["cost"]["total_low"] == b["cost"]["total"] - 18
    rules = {c["rule"] for c in b["policy"]["checks"] if c["status"] == "unverified"}
    assert {"HTL-02", "HTL-04"} <= rules
    assert b["data_origin"]["trial"] is True
    assert "待核" in b["verdict"]["label"]


def test_missing_candidates_reason():
    out, back, hotel = catalog_results()
    b = brief_for(req(5000), out, back, dict(hotel, options=[], best=None, cheapest=None))
    assert b["comparison"]["available"] is False and "酒店" in b["comparison"]["reason"]
    assert b["verdict"]["code"] == "incomplete"


def test_date_mismatch_needs_change_request():
    out, back, hotel = catalog_results()
    b = brief_for(req(5000, return_date="2026-10-31"), out, back, hotel)
    assert b["verdict"]["code"] == "hard_violation" and b["verdict"]["approvable"] is False
    assert "## 审批概览" in brief_markdown(b)


def test_hard_checks_missing_parts_not_all_met():
    from core.brief import _hard_checks
    out, back, hotel = catalog_results()
    r = req(5000)
    ob, ib, hb = out["best"], back["best"], dict(hotel["best"], city="深圳")
    cases = {
        "missing inbound": (ob, None, hb),
        "missing hotel": (ob, ib, None),
        "unknown date": (dict(ob, date=""), ib, hb),
        "unknown city": (ob, ib, dict(hb, city=None)),
    }
    for name, (o, i, h) in cases.items():
        rows = _hard_checks(r, o, i, h)
        assert not all(x["status"] == "met" for x in rows), name
        assert all(x["status"] in ("met", "unverified") for x in rows), name
    assert all(x["status"] == "met" for x in _hard_checks(r, ob, ib, hb))
    # 缺返程时审批卡结论为信息不足，不能批准
    b = brief_for(r, out, dict(back, options=[], best=None, cheapest=None), hotel)
    assert b["verdict"]["code"] == "incomplete" and b["verdict"]["approvable"] is False
    b = brief_for(r, out, back, dict(hotel, best=dict(hotel["best"], checkout="")))
    assert b["verdict"]["code"] == "incomplete", b["verdict"]


def test_decision_rules():
    from core.brief import DecisionError, check_decision as c

    def bad(*args):
        try:
            c(*args)
        except DecisionError:
            return True
        return False

    assert c("within_budget", True, None, "") == "approve"
    assert c("within_budget", True, "approve", "") == "approve"
    assert bad("within_budget", True, "budget_exception", "x")
    assert bad("over_budget", True, None, "理由")
    assert bad("over_budget", True, "approve", "理由")
    assert bad("over_budget", True, "budget_exception", "  ")
    assert c("over_budget", True, "budget_exception", "客户不可改期") == "budget_exception"
    for v in ("hard_violation", "incomplete"):
        assert bad(v, True, None, "x") and bad(v, True, "budget_exception", "x")
        assert c(v, False, "return", "请改日期") == "return"
        assert c(v, False, None, "") == "reject"
    assert bad("within_budget", False, "approve", "")
    assert bad("within_budget", True, "return", "")
    assert c(None, True, None, "") == "approve"  # legacy（无审批卡）


def test_gate_first_decision_wins_and_auto_rules():
    import threading
    from core.brief import DecisionError
    from core.engine import ApprovalGate

    gate = ApprovalGate(mode="remote", timeout=5)
    req1 = gate.create(None, action="t", verdict="over_budget")
    try:
        gate.resolve(req1.id, True, "", None)
        raise AssertionError("over_budget 无例外不应批准")
    except DecisionError:
        pass
    assert req1.status == "pending"
    results = []
    barrier = threading.Barrier(2)

    def click(approved, decision, note):
        barrier.wait()
        try:
            results.append(gate.resolve(req1.id, approved, note, decision))
        except DecisionError:
            results.append("err")

    ts = [threading.Thread(target=click, args=(True, "budget_exception", "理由")),
          threading.Thread(target=click, args=(False, "return", "改"))]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert sorted(map(str, results)) == ["False", "True"], results
    first = req1.status
    assert gate.resolve(req1.id, False, "再次点击", "reject") is False
    assert req1.status == first and req1.decision in ("budget_exception", "return")

    # 自动审批（CLI）：预算内/超预算都放行并记为自动放行；信息不足不放行
    sim = ApprovalGate(mode="auto")
    for verdict, ok in (("within_budget", True), ("over_budget", True), ("incomplete", False), ("hard_violation", False)):
        r = sim.create(None, verdict=verdict)
        assert sim.wait(r) is ok, verdict
        assert r.status == ("auto-approved" if ok else "blocked")
        assert "自动审批" in r.note or not ok
    # 网页自动审批：超预算例外不自动批准，转人工等待
    web = ApprovalGate(mode="auto", timeout=0.6, allow_exception=False)
    r = web.create(None, verdict="over_budget")
    assert web.wait(r) is False and r.status == "timeout"
    r2 = web.create(None, verdict="within_budget")
    assert web.wait(r2) is True and r2.status == "auto-approved"


def test_narrative_guard_and_labels():
    from core.brief import approval_label, failed_brief, narrative_conflicts, narrative_from_brief
    out, back, hotel = catalog_results()
    masked = dict(hotel["options"][0], price=79.0, price_lower=70.0, price_display="¥7x", price_is_range=True)
    masked.pop("distance_km", None)
    masked.pop("refundable", None)
    b = brief_for(req(4000), out, back, dict(hotel, options=[masked], best=masked),
                  approvals=[{"status": "approved", "approval_id": "a1", "note": "ok"}])
    bad = "## 结论\n合规性得分 100，无违规项。\n审批状态为自动批准。\n住宿单价 79 元，共 2 晚。"
    issues = narrative_conflicts(bad, b)
    assert len(issues) == 3, issues
    good = narrative_from_brief(b)
    assert narrative_conflicts(good, b) == [], narrative_conflicts(good, b)
    assert "已批准" in good and "待核" in good
    assert approval_label({"status": "auto-approved"}) == "自动放行"
    assert approval_label({"status": "rejected", "decision": "return"}).startswith("退回修改")
    assert approval_label({"status": "approved", "channel": "local-api-simulated"}) == "已批准"
    fb = failed_brief(req(4000), "r", "boom")
    assert fb["verdict"]["code"] == "incomplete" and "审批卡生成失败" in fb["summary_text"]


def test_intake_purpose_not_city_and_draft_title():
    from core.intake import rule_intake
    from core.tools import draft_itinerary
    for goal in ("安排 2026-12-04 上海到深圳客户拜访，2026-12-06 返回，预算 4000 元",
                 "安排 2026-12-04 上海到义乌客户拜访，2026-12-06 返回，预算 4000 元",
                 "2026-12-04 深圳客户拜访，上海出发，12-06 回，预算 4000"):
        r = rule_intake(goal)
        assert r.origin == "上海" and "拜访" not in r.destination and r.purpose == "客户拜访", (goal, r.destination)
    out, back, hotel = catalog_results()
    d = draft_itinerary(goal="上海到深圳客户拜访", outbound=out["best"], inbound=back["best"], hotel=hotel["best"],
                        budget=5000, nights=2)
    assert d["markdown"].splitlines()[0] == "# 差旅方案 · 目的地 深圳 · 事由 客户拜访"
    assert "仅覆盖已核验字段" in d["markdown"]


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in tests:
        fn()
        print("ok", fn.__name__)
    print(f"{len(tests)}/{len(tests)} passed")
