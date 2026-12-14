"""Validate business knowledge and build offline reading artifacts (standard library)."""

import argparse
import html
import json
import re
import sys
from pathlib import Path


KINDS = {
    "requirement": ("需求", "problem benefit boundary"),
    "story": ("用户故事", "who situation goal outcome exceptions"),
    "object": ("业务对象", "attributes relationships states lifecycle"),
    "behavior": ("业务操作", "actor preconditions inputs results failures"),
    "rule": ("业务规则", "level conditions inputs applies_to outcomes"),
    "process": ("流程与联动", "trigger steps branches end exceptions"),
    "report": ("查询统计", "purpose sources joins calculation output"),
    "role": ("角色", "responsibility permissions"),
    "scenario": ("验收场景", "given when then category"),
}
FIELDS = dict(
    problem="解决的问题", benefit="预期价值", boundary="范围与限制", who="使用者",
    situation="工作场景", goal="希望完成的工作", outcome="期望改善", exceptions="例外处理",
    attributes="属性与口径", relationships="关系与引用后果", states="状态与变化条件",
    lifecycle="生命周期", actor="执行者", preconditions="前置条件", inputs="输入与来源",
    results="执行结果", failures="失败、重复与撤销", level="规则归属", conditions="判断条件",
    applies_to="适用范围", outcomes="判定结果", trigger="触发条件", steps="步骤与职责",
    branches="分支", end="结束条件", purpose="业务目的", sources="数据来源",
    joins="关联口径", calculation="计算口径", output="查询结果", responsibility="职责",
    permissions="权限及数据范围", given="初始条件", when="操作或事件", then="预期结果",
    category="场景类别",
)
STATUS = {"confirmed": "已确认", "proposed": "建议", "open": "待确认"}
SCOPE = {"included": "本次涉及", "deferred": "暂缓", "excluded": "本次不做"}
CONTEXT = {"current": "现状", "target": "目标", "shared": "共同适用"}
PHASE = {"draft": "探索草稿", "ready": "已确认成果", "paused": "已暂存"}
DECISION = dict(pending="待决定", do="现在做", reduce="缩小范围做", validate="先验证",
                defer="暂缓", decline="本次不做")
RELATIONS = {
    "supports": (set(KINDS) - {"requirement", "scenario"}, {"requirement"}),
    "verifies": ({"scenario"}, {"requirement"}),
    "affects": ({"behavior"}, {"object"}),
    "governed_by": ({"behavior", "process"}, {"rule"}),
    "performed_by": ({"behavior"}, {"role"}),
    "uses": ({"report"}, {"object"}),
    "contains": ({"process"}, {"behavior"}),
    "depends_on": ({"requirement"}, {"requirement"}),
    "related_to": (set(KINDS), set(KINDS)),
}
ID = re.compile(r"[A-Za-z][A-Za-z0-9_-]*\Z")


def validate(data):
    """Return structural errors and draft completeness warnings, without mutating input."""
    errors, warnings = [], []

    def fail(path, message):
        errors.append(f"{path}: {message}")

    def shape(value, keys, path):
        if not isinstance(value, dict):
            fail(path, "expected object")
            return False
        for key in sorted(set(keys) - value.keys()):
            fail(path, f"missing {key}")
        for key in sorted(value.keys() - set(keys)):
            fail(path, f"unknown field {key}")
        return True

    def string(value, path):
        if not isinstance(value, str) or not value.strip():
            fail(path, "expected nonempty text")
            return False
        return True

    def choice(value, choices, path):
        if not isinstance(value, str) or value not in choices:
            fail(path, f"expected one of {', '.join(choices)}")

    def strings(value, path):
        if not isinstance(value, list):
            fail(path, "expected text array")
            return []
        for index, text in enumerate(value):
            string(text, f"{path}[{index}]")
        return [x for x in value if isinstance(x, str) and x.strip()]

    if not shape(data, "version title phase sources items relations value".split(), "model"):
        return errors, warnings
    if type(data.get("version")) is not int or data["version"] != 1:
        fail("version", "expected 1")
    string(data.get("title"), "title")
    choice(data.get("phase"), PHASE, "phase")
    collections = {}
    for key in ("sources", "items", "relations"):
        value = data.get(key)
        if not isinstance(value, list):
            fail(key, "expected array")
            value = []
        collections[key] = value

    ids, sources, items = set(), {}, {}

    def register(value, path):
        identifier = value.get("id")
        if not isinstance(identifier, str) or not ID.fullmatch(identifier):
            fail(path, "invalid id")
            return None
        if identifier in ids:
            fail(path, f"duplicate id {identifier}")
        ids.add(identifier)
        return identifier

    for index, source in enumerate(collections["sources"]):
        path = f"sources[{index}]"
        if not shape(source, "id kind label locator summary".split(), path):
            continue
        identifier = register(source, path)
        choice(source.get("kind"), ("user", "document", "code", "observation"), path + ".kind")
        for key in ("label", "locator", "summary"):
            string(source.get(key), path + "." + key)
        if identifier:
            sources[identifier] = source

    def basis(value, path, confirmed=False):
        refs = strings(value, path)
        for ref in refs:
            if ref not in sources:
                fail(path, f"unknown source {ref}")
        if confirmed and not refs:
            fail(path, "confirmed conclusion needs evidence")
        return refs

    for index, item in enumerate(collections["items"]):
        path = f"items[{index}]"
        if not shape(item, "id kind name statement status context scope sources details".split(), path):
            continue
        identifier = register(item, path)
        kind = item.get("kind")
        choice(kind, KINDS, path + ".kind")
        for key in ("name", "statement"):
            string(item.get(key), path + "." + key)
        choice(item.get("status"), STATUS, path + ".status")
        choice(item.get("context"), CONTEXT, path + ".context")
        choice(item.get("scope"), SCOPE, path + ".scope")
        basis(item.get("sources"), path + ".sources", item.get("status") == "confirmed")
        if isinstance(kind, str) and kind in KINDS:
            keys = KINDS[kind][1].split()
            if shape(item.get("details"), keys, path + ".details"):
                for key in keys:
                    string(item["details"].get(key), path + ".details." + key)
        if identifier:
            items[identifier] = item

    seen, valid_relations = set(), []
    for index, relation in enumerate(collections["relations"]):
        path = f"relations[{index}]"
        if not shape(relation, "from to kind label status sources".split(), path):
            continue
        start, end, kind = (relation.get(k) for k in ("from", "to", "kind"))
        string(relation.get("label"), path + ".label")
        choice(relation.get("status"), STATUS, path + ".status")
        basis(relation.get("sources"), path + ".sources", relation.get("status") == "confirmed")
        choice(kind, RELATIONS, path + ".kind")
        if not isinstance(start, str) or start not in items or not isinstance(end, str) or end not in items:
            fail(path, "unknown relation endpoint")
            continue
        if start == end:
            fail(path, "self relation is not allowed")
        if isinstance(kind, str) and kind in RELATIONS:
            left, right = RELATIONS[kind]
            start_kind, end_kind = items[start].get("kind"), items[end].get("kind")
            if not isinstance(start_kind, str) or not isinstance(end_kind, str) or start_kind not in left or end_kind not in right:
                fail(path, "relation endpoint types do not match")
            key = (start, end, kind)
            if key in seen:
                fail(path, "duplicate relation")
            seen.add(key)
            valid_relations.append(relation)

    value = data.get("value")
    value_keys = "problem benefit costs recommendation reason revisit basis alternatives unknowns decision_sources decision decision_status".split()
    if shape(value, value_keys, "value"):
        for key in "problem benefit costs recommendation reason revisit".split():
            string(value.get(key), "value." + key)
        for key in ("alternatives", "unknowns"):
            strings(value.get(key), "value." + key)
        basis(value.get("basis"), "value.basis")
        decision_refs = basis(value.get("decision_sources"), "value.decision_sources")
        choice(value.get("decision"), DECISION, "value.decision")
        choice(value.get("decision_status"), STATUS, "value.decision_status")
        if value.get("decision_status") == "confirmed":
            if value.get("decision") == "pending":
                fail("value.decision", "confirmed decision cannot be pending")
            if not any(sources.get(ref, {}).get("kind") == "user" for ref in decision_refs):
                fail("value.decision_sources", "confirmed decision needs user evidence")

    ready = data.get("phase") == "ready"

    def incomplete(message):
        (errors if ready else warnings).append(message)

    if not items:
        incomplete("No knowledge items yet")
    requirements = [x for x in items.values() if x.get("kind") == "requirement"]
    if not requirements:
        incomplete("No requirements yet")
    for item in items.values():
        identifier, kind = item["id"], item.get("kind")
        if isinstance(kind, str) and kind in {"story", "behavior", "rule", "process", "report", "scenario"}:
            expected = "verifies" if kind == "scenario" else "supports"
            if not any(r["from"] == identifier and r["kind"] == expected for r in valid_relations):
                incomplete(f"{identifier}: missing requirement trace")
        if item.get("scope") == "included":
            if ready and item.get("status") != "confirmed":
                fail(identifier, "ready model has unconfirmed in-scope item")
            if kind == "requirement" and not any(
                r["to"] == identifier and r["kind"] == "verifies"
                and items[r["from"]].get("scope") == "included" for r in valid_relations
            ):
                incomplete(f"{identifier}: missing in-scope acceptance scenario")
    if ready:
        if not isinstance(value, dict) or value.get("decision_status") != "confirmed":
            fail("value", "ready model requires confirmed value discussion decision")
        for index, relation in enumerate(valid_relations):
            if any(items[relation[k]].get("scope") == "included" for k in ("from", "to")):
                if relation.get("status") != "confirmed":
                    fail(f"relations[{index}]", "ready model has unconfirmed in-scope relation")
    return errors, warnings


def md(text):
    return html.escape(str(text), quote=False).replace("[", r"\[").replace("]", r"\]")


def warning_text(message):
    if message == "No knowledge items yet":
        return "尚未整理业务知识条目。"
    if message == "No requirements yet":
        return "尚未整理对应的业务需求。"
    if message.endswith(": missing requirement trace"):
        return message.split(":", 1)[0] + "：尚未关联对应业务需求。"
    if message.endswith(": missing in-scope acceptance scenario"):
        return message.split(":", 1)[0] + "：尚缺本次范围内的验收场景。"
    return message


def render_markdown(data, warnings):
    by_id = {x["id"]: x for x in data["items"]}
    lines = [f"# {md(data['title'])} · 业务知识模型说明", "",
             f"成果状态：{PHASE[data['phase']]}。", "",
             "业务需求、用户故事和本次价值取舍见 [需求文档](需求文档.md)。", ""]
    if warnings:
        lines += ["当前尚有结构完整性缺口，详见文末。", ""]
    v = data["value"]
    lines += ["## 价值与范围决定", "", f"{DECISION[v['decision']]}（{STATUS[v['decision_status']]}）", ""]
    for key, label in (("problem", "解决的问题"), ("benefit", "预期价值"), ("costs", "投入"),
                       ("recommendation", "建议"), ("reason", "决定依据"), ("revisit", "复议或验证条件")):
        lines += [f"**{label}**：{md(v[key])}", ""]
    for key, label in (("alternatives", "备选办法"), ("unknowns", "待核实信息"),
                       ("basis", "价值依据"), ("decision_sources", "决定依据编号")):
        lines += [f"**{label}**：" + ("；".join(md(x) for x in v[key]) or "无记录"), ""]
    for kind, (label, _) in KINDS.items():
        group = [x for x in data["items"] if x["kind"] == kind]
        if not group:
            continue
        lines += [f"## {label}", ""]
        for item in group:
            lines += [f'<a id="{item["id"]}"></a>', f"### {md(item['name'])} · {item['id']}", "",
                      f"{STATUS[item['status']]} / {CONTEXT[item['context']]} / {SCOPE[item['scope']]}", "",
                      md(item["statement"]), ""]
            for field in KINDS[kind][1].split():
                lines += [f"**{FIELDS[field]}**", "", md(item["details"][field]), ""]
            lines += ["**依据**：" + ("、".join(item["sources"]) or "待补充"), ""]
            for relation in data["relations"]:
                if item["id"] not in (relation["from"], relation["to"]):
                    continue
                start, end = by_id[relation["from"]], by_id[relation["to"]]
                lines += [f"- [{md(start['name'])}](#{start['id']}) → {md(relation['label'])} → "
                          f"[{md(end['name'])}](#{end['id']})（{STATUS[relation['status']]}；依据："
                          + ("、".join(relation["sources"]) or "待补充") + "）"]
            if kind == "requirement":
                lines += [f"- [阅读对应业务需求](需求文档.md#{item['id']})"]
            lines.append("")
    lines += ["## 依据索引", ""]
    for source in data["sources"]:
        lines += [f"### {source['id']} · {md(source['label'])}", "", md(source["locator"]), "",
                  md(source["summary"]), ""]
    if warnings:
        lines += ["## 完整性待补充", "", "下列检查仅覆盖结构；业务含义仍需核对。", ""]
        lines += [f"- {md(warning_text(w))}" for w in warnings]
    return "\n".join(lines) + "\n"


def render_html(data):
    template = Path(__file__).resolve().parent.parent / "assets" / "graph.html"
    payload = json.dumps(data, ensure_ascii=False).replace("&", "\\u0026").replace(
        "<", "\\u003c").replace(">", "\\u003e")
    return template.read_text(encoding="utf-8").replace("__MODEL_DATA__", payload)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("validate", "build"))
    parser.add_argument("model", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)
    try:
        data = json.loads(args.model.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)
        errors, warnings = validate(data)
        for warning in warnings:
            print("WARNING: " + warning)
        if errors:
            for error in errors:
                print("ERROR: " + error, file=sys.stderr)
            return 2
        if args.action == "build":
            if args.out is None:
                parser.error("build requires --out")
            targets = [args.out / "业务知识模型说明.md", args.out / "知识图谱.html"]
            if any(path.resolve() == args.model.resolve() for path in targets):
                raise ValueError("Output would replace input model")
            if not args.overwrite and any(path.exists() for path in targets):
                raise ValueError("Output exists; verify ownership before using --overwrite")
            # Render both artifacts before writing either file.
            content = [render_markdown(data, warnings), render_html(data)]
            args.out.mkdir(parents=True, exist_ok=True)
            for target, text in zip(targets, content):
                target.write_text(text, encoding="utf-8")
            print("Built: " + ", ".join(str(x) for x in targets))
        print("Model structure is valid; review business meaning separately.")
        return 0
    except (OSError, ValueError, TypeError, RecursionError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
