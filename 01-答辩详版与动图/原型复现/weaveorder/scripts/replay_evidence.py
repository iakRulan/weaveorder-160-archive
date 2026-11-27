#!/usr/bin/env python3
"""把仓库内的原始运行证据转换成网页可只读打开的运行，原始文件不改。

    python scripts/replay_evidence.py                  # 转换 evidence/ 下全部证据（默认）
    python scripts/replay_evidence.py <归档目录> --run-id evidence-xxx   # 转换任意归档目录

规则：

* 原始 result.json / trace.jsonl / plan*.json / report.md 保存在 ``evidence/<原 run_id>/``，不修改。
* 网页展示副本写到 ``runs/<展示 id>/``：plan*.json 原样复制；trace.jsonl 只统一审批卡事件与审批备注的措辞；
  result.json 的审批卡、摘要和报告统一由同一份审批卡事实生成，原模型摘要保存在 ``original_narrative``。
* 若原运行已保存完整审批卡（approval_brief），保留其候选对照、查询时间与候选池大小，只按当前规则重算结论与措辞；
  否则从 step_results 摘要重建（摘要按 1500 字截断，只取完整可读的候选，标注「部分候选池」）。
* 不调用飞猪、不调用模型、不读取 .env。
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.brief import (  # noqa: E402
    brief_markdown, build_brief, narrative_conflicts, narrative_from_brief, upgrade_brief,
)
from core.config import RUNS_DIR  # noqa: E402

EVIDENCE_DIR = ROOT / "evidence"

# 仓库内证据 → 网页展示 id 与标签
KNOWN = {
    "20261125-002213-680": ("evidence-live-20261125-002213-680", "飞猪实时查价 · 书生规划（11-25）"),
    "20261124-234138-696": ("evidence-fallback-20261124-234138-696", "书生超时 · 规则回退（11-24）"),
    "20261124-233504-575": ("evidence-intern-plan-20261124-233504-575", "书生规划（11-24）"),
}

# 这些实测里的审批不是审批人在网页上点击，而是联调时由脚本/页面逻辑调用审批接口提交，据实标注。
APPROVAL_CHANNEL = {
    "20261125-002213-680": ("local-api-simulated", "网页审批"),
    "20261124-234138-696": ("miniprogram-http-simulated", "小程序审批"),
    "20261124-233504-575": ("local-api-simulated", "网页审批"),
}


def _clean_note(note: str) -> str:
    """去掉联调时写在审批备注前的说明前缀，只保留审批意见。"""

    return re.sub(r"^[^：:]{0,12}联调[：:]\s*", "", str(note or ""))


def _display_event(event: dict) -> dict:
    """展示副本里的审批卡事件与审批备注按当前措辞输出；evidence/ 原文件不变。"""

    event = dict(event)
    if event.get("type") == "approval_brief" and isinstance(event.get("brief"), dict):
        event["brief"] = upgrade_brief(event["brief"])
    if isinstance(event.get("note"), str):
        event["note"] = _clean_note(event["note"])
    return event


def _complete_objects(text: str, key: str = '"options": [') -> List[dict]:
    """从被截断的 JSON 摘要里取出 options 数组中完整的对象。"""

    start = text.find(key)
    if start < 0:
        return []
    pos = start + len(key)
    decoder = json.JSONDecoder()
    rows: List[dict] = []
    while pos < len(text):
        while pos < len(text) and text[pos] in " ,\n":
            pos += 1
        if pos >= len(text) or text[pos] != "{":
            break
        try:
            obj, end = decoder.raw_decode(text, pos)
        except json.JSONDecodeError:
            break  # 截断处
        if isinstance(obj, dict):
            rows.append(obj)
        pos = end
    return rows


def _head(text: str) -> Dict[str, Any]:
    head: Dict[str, Any] = {}
    for key in ("origin", "destination", "date", "city", "checkin", "checkout"):
        match = re.search(rf'"{key}": "([^"]*)"', text[:400])
        if match:
            head[key] = match.group(1)
    return head


def _pick(options: List[dict], field: str, value: Any) -> Optional[dict]:
    return next((o for o in options if o.get(field) == value), None)


def _rebuild_partial(result: Dict[str, Any], approvals: List[dict], run_id: str) -> Dict[str, Any]:
    facts = result.get("facts") or {}
    steps = (result.get("plan") or {}).get("steps") or []
    raw = result.get("step_results") or {}
    quotes = facts.get("quotes") or []
    counts = {q.get("label"): q.get("count") for q in quotes}
    trial = any(q.get("trial") for q in quotes)

    def search(tool: str) -> List[Dict[str, Any]]:
        found = []
        for step in steps:
            if step.get("tool") != tool or step.get("id") not in raw:
                continue
            text = raw[step["id"]]
            options = _complete_objects(text)
            res = dict(_head(text))
            res.update({
                "options": options,
                "source": (options[0].get("source") if options else result.get("quote_source")),
                "trial": trial,
                "fetched_at": options[0].get("fetched_at") if options else None,
                "_partial_pool": True,
            })
            found.append(res)
        return found

    request = SimpleNamespace(**(result.get("request") or {}))
    flights = search("search_flights")
    outbound = next((f for f in flights if f.get("origin") == request.origin), None)
    inbound = next((f for f in flights if f.get("origin") == request.destination), None)
    hotels = search("search_hotels")
    hotel = hotels[0] if hotels else None
    if outbound:
        outbound["best"] = _pick(outbound["options"], "flight_no", facts.get("outbound_flight"))
        outbound["count_original"] = counts.get(f"{request.origin} → {request.destination}")
    if inbound:
        inbound["best"] = _pick(inbound["options"], "flight_no", facts.get("inbound_flight"))
        inbound["count_original"] = counts.get(f"{request.destination} → {request.origin}")
    if hotel:
        hotel["best"] = _pick(hotel["options"], "name", facts.get("hotel"))
        hotel["count_original"] = counts.get("住宿")
    return build_brief(
        request=request, outbound_result=outbound, inbound_result=inbound, hotel_result=hotel,
        cost={"total": facts.get("total")}, compliance={"score": facts.get("compliance_score")},
        quote_source=result.get("quote_source") or "flyai", run_id=run_id,
        warnings=result.get("warnings") or [], approvals=approvals, stage="replay",
    )


def convert(src: Path, run_id: str, label: str = "") -> Path:
    result = json.loads((src / "result.json").read_text(encoding="utf-8"))
    events = [
        json.loads(line)
        for line in (src / "trace.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    facts = result.get("facts") or {}
    notes = {e.get("approval_id"): e.get("note", "") for e in events if e.get("type") == "approval_result"}
    channel, channel_text = APPROVAL_CHANNEL.get(result.get("run_id"), ("", ""))
    approvals = [
        dict(a, note=_clean_note(a.get("note") or notes.get(a.get("approval_id"), "")),
             **({"channel": channel} if channel and a.get("status") == "approved" else {}))
        for a in facts.get("approvals") or []
    ]

    stored = facts.get("approval_brief")
    if isinstance(stored, dict) and (stored.get("comparison") or {}).get("rows"):
        brief = upgrade_brief(dict(stored, approvals=approvals or stored.get("approvals") or []))
        pool_mode = "完整候选池"
    else:
        brief = _rebuild_partial(result, approvals, run_id)
        pool_mode = "部分候选池"
    brief["run_id"] = result.get("run_id")  # 摘要引用原运行 ID，便于对照原始 Trace

    initial = result.get("initial_plan") or result.get("plan") or {}
    planner = initial.get("created_by")
    by_model = ((result.get("metrics") or {}).get("llm") or {}).get("by_model") or {}
    planner_label = "书生 Intern-S2 规划" if planner == "llm" else "书生超时，规则规划接管"
    brief["replay"] = {
        "source_run_id": result.get("run_id"),
        "source_dir": f"evidence/{result.get('run_id')}" if src.parent == EVIDENCE_DIR else src.name,
        "label": label,
        "planner": planner,
        "planner_label": planner_label,
        "models": sorted(by_model),
        "pool_mode": pool_mode,
        "approval_channel": channel_text or "原 Trace 记录",
        "note": "",
    }

    from core.brief import summary_text
    brief["summary_text"] = summary_text(brief) + f"\n规划：{planner_label}"
    original_narrative = str(result.get("narrative") or "")
    issues = narrative_conflicts(original_narrative, brief)
    narrative = narrative_from_brief(brief)

    trip = brief.get("trip") or {}
    title = (
        f"# 差旅审批报告 · 路线 {trip.get('origin')}⇄{trip.get('destination')}"
        + (f" · 事由 {trip.get('purpose')}" if trip.get("purpose") else "")
    )
    report = "\n\n".join([title, brief_markdown(brief), "## 摘要\n\n" + narrative])

    out_dir = RUNS_DIR / run_id
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    payload = dict(result)
    payload.update({
        "run_id": run_id,
        "replay_of": result.get("run_id"),
        "read_only": True,
        "evidence_label": label,
        "facts": dict(facts, approval_brief=brief, approvals=approvals),
        "narrative": narrative,
        "original_narrative": original_narrative,
        "narrative_guard": issues,
        "report": report,
    })
    (out_dir / "result.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "report.md").write_text(report, encoding="utf-8")
    with (out_dir / "trace.jsonl").open("w", encoding="utf-8") as stream:
        for event in events:
            stream.write(json.dumps(_display_event(event), ensure_ascii=False) + "\n")
    for name in ("plan.json", "plan.initial.json"):
        if (src / name).exists():
            shutil.copyfile(src / name, out_dir / name)
    return out_dir


def convert_all() -> List[Path]:
    outputs = []
    for src in sorted(p for p in EVIDENCE_DIR.iterdir() if (p / "result.json").exists()):
        run_id, label = KNOWN.get(src.name, (f"evidence-{src.name}", src.name))
        outputs.append(convert(src, run_id, label))
    return outputs


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", type=Path, nargs="?")
    parser.add_argument("--run-id")
    args = parser.parse_args()
    if args.source is None:
        for out in convert_all():
            print(out)
        return
    src = args.source.resolve()
    result = json.loads((src / "result.json").read_text(encoding="utf-8"))
    run_id, label = KNOWN.get(result.get("run_id"), (args.run_id or f"evidence-{result.get('run_id')}", ""))
    run_id = args.run_id or run_id
    if not re.fullmatch(r"[A-Za-z0-9._-]{1,80}", run_id):
        raise SystemExit("run-id 只能包含字母、数字、点、下划线和连字符")
    print(convert(src, run_id, label))


if __name__ == "__main__":
    main()
