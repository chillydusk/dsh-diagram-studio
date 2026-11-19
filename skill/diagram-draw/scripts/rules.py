"""Machine-checkable standard-element rules loaded from rules.json."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .model import all_texts


@dataclass
class RuleIssue:
    severity: str
    code: str
    message: str
    target: str = ""
    field: str = ""
    suggestion: str = ""

    def format(self) -> str:
        bits = [f"[{self.code}] {self.message}"]
        if self.target:
            bits.append(f"target={self.target}")
        if self.field:
            bits.append(f"field={self.field}")
        if self.suggestion:
            bits.append(f"建议: {self.suggestion}")
        return " | ".join(bits)


def load_rules(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _forbid(texts: list[str], forbidden: list[str], issues: list[RuleIssue]) -> None:
    for text in texts:
        for bad in forbidden:
            if bad and bad in text:
                issues.append(
                    RuleIssue(
                        "error",
                        "forbidden_element",
                        f"出现禁止元素“{bad}”",
                        target=text,
                        suggestion="删除照片/3D/渐变/发光/阴影等装饰，保持教材线图",
                    )
                )


def _canonical(label: str, aliases: dict) -> str:
    for canonical, values in aliases.items():
        if canonical in label:
            return canonical
        for value in values:
            if value in label:
                return canonical
    return label


def _edge_matches(actual: dict, rule: dict, labels: dict[str, str], aliases: dict) -> bool:
    a_from = _canonical(labels.get(str(actual.get("from")), ""), aliases)
    a_to = _canonical(labels.get(str(actual.get("to")), ""), aliases)
    r_from = str(rule.get("from", ""))
    r_to = str(rule.get("to", ""))
    pairs = [(a_from, a_to)]
    if str(actual.get("arrow", "end")) == "both":
        pairs.append((a_to, a_from))
    if not any(r_from in a and r_to in b for a, b in pairs):
        return False
    if rule.get("label") and str(actual.get("label", "")) != str(rule["label"]):
        return False
    if rule.get("arrow") and str(actual.get("arrow", "end")) != str(rule["arrow"]):
        return False
    return True


def check(bp: dict, rules: dict) -> list[RuleIssue]:
    issues: list[RuleIssue] = []
    global_forbid = rules.get("global", {}).get("forbid", [])
    _forbid(all_texts(bp), global_forbid, issues)
    meta = bp.get("meta", {})
    subtype = str(meta.get("diagram", ""))
    if "block" in bp and subtype in rules:
        spec = rules[subtype]
        _forbid(all_texts(bp), spec.get("forbid", []), issues)
        nodes = bp["block"].get("nodes", [])
        labels = {str(n.get("id")): str(n.get("label", "")) for n in nodes}
        aliases = spec.get("aliases", {})
        for required in spec.get("required", []):
            if not any(_canonical(label, aliases) == required for label in labels.values()):
                issues.append(
                    RuleIssue(
                        "error",
                        "missing_required",
                        f"缺少标准要素“{required}”",
                        field="block.nodes",
                        suggestion=f"补一个 label 为“{required}”的节点；若图种不适用，加 --no-rules",
                    )
                )
        for rule_edge in spec.get("edges", []):
            if not any(_edge_matches(e, rule_edge, labels, aliases) for e in bp["block"].get("edges", [])):
                arrow = rule_edge.get("arrow", "end")
                label = rule_edge.get("label", "")
                issues.append(
                    RuleIssue(
                        "error",
                        "missing_edge",
                        f"缺少标准连线：{rule_edge.get('from')} → {rule_edge.get('to')}"
                        + (f"（标注“{label}”）" if label else ""),
                        field="block.edges",
                        suggestion=f"补边并设 arrow={arrow}" + (f"、label={label}" if label else ""),
                    )
                )
        if subtype == "flow":
            kinds = {str(n.get("kind", "")) for n in nodes}
            for kind in spec.get("required_kinds", []):
                if kind not in kinds:
                    issues.append(
                        RuleIssue(
                            "error",
                            "missing_flow_symbol",
                            f"流程图缺少 {kind} 形状",
                            field="block.nodes",
                            suggestion=f"加一个 kind={kind} 的节点（起止用圆角，判断用菱形）",
                        )
                    )
            dashed = [e for e in bp["block"].get("edges", []) if e.get("style") == "dashed"]
            if len(dashed) < int(spec.get("min_dashed", 0)):
                issues.append(
                    RuleIssue(
                        "error",
                        "missing_dashed_branch",
                        "流程图缺少虚线分支",
                        field="block.edges",
                        suggestion="给失败/异常分支加 style=dashed",
                    )
                )
            out_counts: dict[str, int] = {}
            for edge in bp["block"].get("edges", []):
                out_counts[str(edge.get("from"))] = out_counts.get(str(edge.get("from")), 0) + 1
            for node in nodes:
                if node.get("kind") == "decision" and out_counts.get(str(node.get("id")), 0) < int(spec.get("decision_min_out", 2)):
                    issues.append(
                        RuleIssue(
                            "error",
                            "decision_branch_count",
                            f"判断节点 {node.get('id')} 少于两条出边",
                            target=str(node.get("id")),
                            field="block.edges",
                            suggestion="补“是/否”两条分支，并给分支加 label",
                        )
                    )
        if subtype == "hierarchy":
            rows = bp["block"].get("rows", [])
            if len(rows) < int(spec.get("min_layers", 3)):
                issues.append(
                    RuleIssue(
                        "error",
                        "hierarchy_layers",
                        f"层次图不足 {spec.get('min_layers', 3)} 层",
                        field="block.rows",
                        suggestion="增加一行，并用 group 框住每层",
                    )
                )
            if spec.get("require_groups") and not bp["block"].get("groups"):
                issues.append(
                    RuleIssue(
                        "error",
                        "hierarchy_groups",
                        "层次图缺少分层 group 框",
                        field="block.groups",
                        suggestion="为每层加一个 groups 项，标签写层名",
                    )
                )
        if subtype == "topology" and len(nodes) < int(spec.get("min_nodes", 0)):
            issues.append(
                RuleIssue(
                    "error",
                    "topology_nodes",
                    f"拓扑图节点少于 {spec.get('min_nodes')} 个",
                    field="block.nodes",
                    suggestion="补节点，或把图种改成 flow/memory",
                )
            )
    elif "timing" in bp and "timing" in rules:
        spec = rules["timing"]
        _forbid(all_texts(bp), spec.get("forbid", []), issues)
        signals = bp["timing"].get("signals", [])
        names = {str(s.get("name", "")) for s in signals}
        for required in spec.get("required_signals", []):
            if required not in names:
                issues.append(
                    RuleIssue(
                        "error",
                        "missing_signal",
                        f"时序图缺少信号“{required}”",
                        field="timing.signals",
                        suggestion=f"补 {{name: {required}, kind: clock/bit/bus}}",
                    )
                )
        transitions = 0
        for signal in signals:
            kind = signal.get("kind")
            if kind == "clock":
                period = float(signal.get("period", 10))
                transitions += max(0, int(float(bp["timing"].get("duration", 100)) / max(period, 0.1)) * 2)
            elif kind == "bit":
                transitions += len(signal.get("events", []))
            elif kind == "bus":
                transitions += len(signal.get("segments", []))
        if transitions < int(spec.get("min_transitions", 0)):
            issues.append(
                RuleIssue(
                    "error",
                    "too_few_transitions",
                    f"时序跳变不足：{transitions} < {spec.get('min_transitions')}",
                    field="timing.signals",
                    suggestion="补事件/总线段，或降低规则阈值",
                )
            )
        marker_text = " ".join(str(m.get("label", "")) for m in bp["timing"].get("markers", []))
        for required in spec.get("require_markers", []):
            if required not in marker_text:
                issues.append(
                    RuleIssue(
                        "error",
                        "missing_marker",
                        f"缺少关键标注“{required}”",
                        field="timing.markers",
                        suggestion=f"加 marker label 含“{required}”",
                    )
                )
    elif "circuit" in bp and "circuit" in rules:
        spec = rules["circuit"]
        _forbid(all_texts(bp), spec.get("forbid", []), issues)
        comps = bp["circuit"].get("components", [])
        types = {str(c.get("type", "")) for c in comps}
        for required in spec.get("required_types", []):
            if required not in types:
                issues.append(
                    RuleIssue(
                        "error",
                        "missing_component_type",
                        f"电路缺少标准元件类型“{required}”",
                        field="circuit.components",
                        suggestion=f"补一个 type={required} 的元件",
                    )
                )
        if len(comps) < int(spec.get("min_components", 0)):
            issues.append(
                RuleIssue(
                    "error",
                    "too_few_components",
                    f"电路元件不足：{len(comps)} < {spec.get('min_components')}",
                    field="circuit.components",
                    suggestion="补元件，或把图种改成 block",
                )
            )
        if len(bp["circuit"].get("junctions", [])) < int(spec.get("min_junctions", 0)):
            issues.append(
                RuleIssue(
                    "error",
                    "missing_junction",
                    "电路缺少节点圆点",
                    field="circuit.junctions",
                    suggestion="三线以上交汇处补 junctions 坐标",
                )
            )
    return issues
