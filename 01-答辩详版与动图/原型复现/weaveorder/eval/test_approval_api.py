#!/usr/bin/env python3
"""审批 HTTP 接口验收（离线：规则规划 + 内置目录，不调用模型或飞猪，运行写入临时目录）。

    python eval/test_approval_api.py
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
import time
from pathlib import Path

TMP = tempfile.mkdtemp(prefix="weave-api-test-")
os.environ["WEAVE_RUNS_DIR"] = TMP
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient  # noqa: E402

from app.server import app  # noqa: E402

client = TestClient(app)
GOAL = "帮我安排 2026-10-28 上海到深圳的客户拜访，10-30 返回，预算 {b} 元，偏好早班机"


def start(budget: int, auto: bool = False) -> str:
    r = client.post("/api/runs", json={"goal": GOAL.format(b=budget), "mock": True, "use_memory": False,
                                        "auto_approve": auto, "quote_source": "catalog"})
    assert r.status_code == 200, r.text
    return r.json()["run_id"]


def wait_pending(run_id: str) -> dict:
    for _ in range(100):
        data = client.get(f"/api/runs/{run_id}").json()
        if data.get("pending"):
            assert data.get("approval_brief"), "有待审批时应返回审批卡"
            return data
        time.sleep(0.1)
    raise AssertionError("没有进入待审批")


def wait_done(run_id: str) -> dict:
    for _ in range(100):
        data = client.get(f"/api/runs/{run_id}").json()
        if not data.get("active") and data.get("report"):
            return data
        time.sleep(0.1)
    raise AssertionError("运行未结束")


def approve(run_id: str, aid: str, **body) -> "object":
    return client.post(f"/api/runs/{run_id}/approve", json={"approval_id": aid, **body})


def trace_approvals(run_id: str) -> list:
    lines = (Path(TMP) / run_id / "trace.jsonl").read_text(encoding="utf-8").splitlines()
    return [json.loads(x) for x in lines if '"approval_result"' in x]


def test_over_budget_requires_exception_and_reason():
    rid = start(2000)
    data = wait_pending(rid)
    assert data["approval_brief"]["verdict"]["code"] == "over_budget"
    aid = data["pending"][0]["approval_id"]
    assert approve(rid, aid, approved=True).status_code == 422
    assert approve(rid, aid, approved=True, decision="approve", note="x").status_code == 422
    assert approve(rid, aid, approved=True, decision="budget_exception", note=" ").status_code == 422
    ok = approve(rid, aid, approved=True, decision="budget_exception", note="客户不可改期")
    assert ok.status_code == 200 and ok.json()["decision"] == ["budget_exception"], ok.text
    again = approve(rid, aid, approved=False, decision="reject", note="覆盖")
    assert again.status_code in (404, 409), again.text  # 首次决策不可被覆盖
    done = wait_done(rid)
    rec = done["facts"]["approval_brief"]["approvals"][0]
    assert rec["status"] == "approved" and rec["decision"] == "budget_exception"
    assert rec["note"].startswith("[预算例外批准]")
    assert "预算例外批准" in done["facts"]["approval_brief"]["summary_text"]
    ev = trace_approvals(rid)
    assert len(ev) == 1 and ev[0]["decision"] == "budget_exception"


def test_return_for_modification_and_reject():
    rid = start(3000)
    data = wait_pending(rid)
    assert data["approval_brief"]["verdict"]["code"] == "within_budget"
    aid = data["pending"][0]["approval_id"]
    assert approve(rid, aid, approved=True, decision="budget_exception", note="x").status_code == 422
    assert approve(rid, aid, approved=True, decision="return").status_code == 422
    r = approve(rid, aid, approved=False, decision="return", note="请改用最低费用候选")
    assert r.status_code == 200, r.text
    done = wait_done(rid)
    assert done["status"] == "denied"
    rec = done["facts"]["approval_brief"]["approvals"][0]
    assert rec["decision"] == "return" and rec["note"].startswith("[退回修改]")
    assert done["goal"] == GOAL.format(b=3000)  # 「修改后重新申报」带回的原目标


def test_web_auto_approve_cannot_grant_exception():
    rid = start(2000, auto=True)
    data = wait_pending(rid)  # 勾选自动审批也停在人工决策
    aid = data["pending"][0]["approval_id"]
    assert approve(rid, aid, approved=False, decision="reject", note="不同意超支").status_code == 200
    done = wait_done(rid)
    assert done["facts"]["approval_brief"]["approvals"][0]["status"] == "rejected"
    # 预算内的自动放行记为自动放行
    rid2 = start(3000, auto=True)
    done2 = wait_done(rid2)
    rec = done2["facts"]["approval_brief"]["approvals"][0]
    assert rec["status"] == "auto-approved" and "自动审批" in rec["note"]
    assert "自动放行" in done2["report"]


def test_evidence_runs_are_read_only():
    sys.path.insert(0, str(ROOT / "scripts"))
    import replay_evidence

    outs = [p.name for p in replay_evidence.convert_all()]
    assert "evidence-live-20261125-002213-680" in outs
    data = client.get("/api/runs/evidence-live-20261125-002213-680").json()
    assert data["read_only"] is True and data["replay_of"] == "20261125-002213-680"
    b = data["facts"]["approval_brief"]
    assert b["comparison"]["pool"]["outbound"] == 8 and not b["comparison"]["pool"].get("partial")
    assert b["cost"]["total"] == 1138 and b["cost"]["total_low"] == 1120 and b["policy"]["unverified"] == 4
    assert b["data_origin"]["fetched_at"].startswith("2026-11-25 00:22")
    assert "合规性得分 100" not in data["narrative"] and data["narrative_guard"]
    assert "审批记录：已批准" in b["summary_text"] and "联调" not in b["summary_text"]
    fb = client.get("/api/runs/evidence-fallback-20261124-234138-696").json()["facts"]["approval_brief"]
    assert fb["comparison"]["pool"]["partial"] is True and fb["comparison"]["pool"]["original"]["outbound"] == 10
    assert approve("evidence-live-20261125-002213-680", "x", approved=True).status_code == 404


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in tests:
        fn()
        print("ok", fn.__name__)
    print(f"{len(tests)}/{len(tests)} passed · runs in {TMP}")
