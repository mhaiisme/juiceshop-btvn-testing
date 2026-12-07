#!/usr/bin/env python3
"""
Reproducible Source Code Survey & Unit Counter for OWASP Juice Shop v17.1.1
---------------------------------------------------------------------------
Scans the backend unit-testing scope defined by package.json -> nyc.include:
  - routes/*.ts
  - lib/*.ts (plus separate audit of lib/startup/*.ts)
  - models/*.ts
  - server.ts

Unit Definition (Addressable Exported Callable Unit):
  Each independently exported/routed callable function, Express route handler
  factory, middleware factory, Express router handler (router.get/post/...),
  exported object method, or Sequelize model initializer exported by a module
  in the backend test scope.

Also separately counts Sequelize model attribute setters/hooks and non-exported
top-level helper functions for 100% transparency.
"""

from __future__ import annotations
import json
import re
import sys
from pathlib import Path
from typing import Dict, List

JUICE_SHOP_ROOT = Path(
    sys.argv[1]
    if len(sys.argv) > 1
    else r"C:\Users\doanm\.gemini\antigravity\scratch\juice-shop-v17.1.1"
)

EXPORT_PATTERNS = [
    (
        "module.exports (default fn)",
        re.compile(
            r"^\s*module\.exports\s*=\s*(?:async\s+)?function(?:\s+([A-Za-z0-9_$]+))?\s*\("
        ),
    ),
    (
        "module.exports (default arrow)",
        re.compile(r"^\s*module\.exports\s*=\s*(?:async\s*)?\([^)]*\)\s*=>"),
    ),
    (
        "module.exports.<name>",
        re.compile(r"^\s*(?:module\.)?exports\.([A-Za-z0-9_$]+)\s*="),
    ),
    (
        "export function",
        re.compile(r"^\s*export\s+(?:default\s+)?(?:async\s+)?function\s+([A-Za-z0-9_$]+)\s*\("),
    ),
    (
        "export const fn",
        re.compile(
            r"^\s*export\s+const\s+([A-Za-z0-9_$]+)\s*(?::[^=]+)?=\s*(?:async\s*)?(?:<[^>]+>\s*\(|(?:\(.*=>|[A-Za-z0-9_$]+\s*=>|function\b))"
        ),
    ),
    (
        "export default fn",
        re.compile(r"^\s*export\s+default\s+(?:async\s+)?function(?:\s+([A-Za-z0-9_$]+))?\s*\("),
    ),
    (
        "export default arrow",
        re.compile(r"^\s*export\s+default\s+(?:async\s*)?\([^)]*\)\s*=>"),
    ),
    (
        "attached export method",
        re.compile(
            r"^\s*([A-Za-z0-9_$]+)\.([A-Za-z0-9_$]+)\s*=\s*(?:async\s*)?(?:\([^)]*\)\s*=>|function\b)"
        ),
    ),
]

NAMED_EXPORT_BLOCK = re.compile(r"^\s*export\s*\{([^}]+)\}")
MODULE_EXPORT_IDENT = re.compile(r"^\s*module\.exports\s*=\s*([A-Za-z0-9_$]+)\s*;?\s*$")
EXPORT_DEFAULT_IDENT = re.compile(r"^\s*export\s+default\s+([A-Za-z0-9_$]+)\s*;?\s*$")
MODULE_EXPORT_OBJ = re.compile(r"^\s*module\.exports\s*=\s*\{")
ROUTER_HANDLER = re.compile(r"^\s*router\.(get|post|put|patch|delete|use)\(\s*['\"]([^'\"]+)['\"]")

TOP_LEVEL_FN = re.compile(r"^(?:async\s+)?function\s+([A-Za-z0-9_$]+)\s*\(")
TOP_LEVEL_CONST_FN = re.compile(
    r"^const\s+([A-Za-z0-9_$]+)\s*(?::[^=]+)?=\s*(?:async\s*)?(?:\([^)]*\)\s*(?::[^=]+)?=>|function\b)"
)
OBJ_METHOD_FN = re.compile(r"^\s{2}([A-Za-z0-9_$]+)\s*:\s*(?:async\s+)?function\s*\(")


def strip_comments_preserve_lines(text: str) -> List[str]:
    out = []
    in_block = False
    for line in text.splitlines():
        i = 0
        res = []
        n = len(line)
        in_str = None
        while i < n:
            ch = line[i]
            if in_block:
                if ch == "*" and i + 1 < n and line[i + 1] == "/":
                    in_block = False
                    i += 2
                else:
                    i += 1
            elif in_str:
                res.append(ch)
                if ch == "\\" and i + 1 < n:
                    res.append(line[i + 1])
                    i += 2
                    continue
                if ch == in_str:
                    in_str = None
                i += 1
            else:
                if ch in ("'", '"', "`"):
                    in_str = ch
                    res.append(ch)
                    i += 1
                elif ch == "/" and i + 1 < n and line[i + 1] == "*":
                    in_block = True
                    i += 2
                elif ch == "/" and i + 1 < n and line[i + 1] == "/":
                    break
                else:
                    res.append(ch)
                    i += 1
        out.append("".join(res))
    return out


def analyze_file(path: Path) -> Dict:
    raw = path.read_text(encoding="utf-8", errors="replace")
    lines = strip_comments_preserve_lines(raw)

    top_fns: Dict[str, int] = {}
    for idx, line in enumerate(lines, 1):
        m = TOP_LEVEL_FN.match(line)
        if m:
            top_fns[m.group(1)] = idx
        else:
            m2 = TOP_LEVEL_CONST_FN.match(line)
            if m2:
                top_fns[m2.group(1)] = idx

    exported_units: List[Dict] = []
    seen_names = set()

    for idx, line in enumerate(lines, 1):
        # Express router handlers (e.g., routes/dataErasure.ts)
        mr = ROUTER_HANDLER.match(line)
        if mr:
            name = f"router.{mr.group(1)}('{mr.group(2)}')"
            if name not in seen_names:
                exported_units.append({"name": name, "line": idx, "kind": "express router handler"})
                seen_names.add(name)
            continue

        matched = False
        for kind, pat in EXPORT_PATTERNS:
            m = pat.match(line)
            if m:
                if kind == "attached export method":
                    base, prop = m.group(1), m.group(2)
                    if base in top_fns:
                        name = f"{base}.{prop}"
                        if name not in seen_names:
                            exported_units.append({"name": name, "line": idx, "kind": kind})
                            seen_names.add(name)
                    matched = True
                    break
                elif kind in ("module.exports (default fn)", "export default fn"):
                    name = m.group(1) or f"default({path.stem})"
                    if name not in seen_names:
                        exported_units.append({"name": name, "line": idx, "kind": kind})
                        seen_names.add(name)
                    matched = True
                    break
                elif kind in ("module.exports (default arrow)", "export default arrow"):
                    # Check if arrow returns a known top-level function: e.g., export default () => retrieveUserList
                    rhs = line.split("=>", 1)[1].strip()
                    name = rhs if rhs in top_fns else f"default({path.stem})"
                    if name not in seen_names:
                        exported_units.append({"name": name, "line": idx, "kind": kind})
                        seen_names.add(name)
                    matched = True
                    break
                else:
                    name = m.group(1)
                    rhs = line.split("=", 1)[1].strip() if "=" in line else ""
                    if kind == "module.exports.<name>":
                        # Exclude pure data/constants exported on module.exports
                        if rhs.startswith("{") and "=>" not in rhs and "function" not in rhs:
                            matched = True
                            break
                        if rhs.startswith("[") or rhs.startswith("new ") or rhs.startswith("'") or rhs.startswith('"'):
                            matched = True
                            break
                        # If RHS is a plain identifier not in top_fns and not a function expression, verify
                        if re.fullmatch(r"[A-Za-z0-9_$]+", rhs) and rhs not in top_fns:
                            matched = True
                            break
                    if name not in seen_names:
                        exported_units.append({"name": name, "line": idx, "kind": kind})
                        seen_names.add(name)
                    matched = True
                    break

        if matched:
            continue

        m_id = MODULE_EXPORT_IDENT.match(line) or EXPORT_DEFAULT_IDENT.match(line)
        if m_id:
            ident = m_id.group(1)
            if ident in top_fns and ident not in seen_names:
                exported_units.append({"name": ident, "line": top_fns[ident], "kind": "default export ident"})
                seen_names.add(ident)
            continue

        m_blk = NAMED_EXPORT_BLOCK.match(line)
        if m_blk:
            items = [x.strip() for x in m_blk.group(1).split(",") if x.strip()]
            for item in items:
                parts = re.split(r"\s+as\s+", item)
                orig = parts[0].strip()
                alias = parts[-1].strip()
                if orig in top_fns and alias not in seen_names:
                    exported_units.append({"name": alias, "line": top_fns[orig], "kind": "export { fn }"})
                    seen_names.add(alias)

    # Exported object literal methods (e.g., lib/insecurity.ts -> authenticatedUsers.put/get/...)
    in_exported_obj = None
    brace_depth = 0
    for idx, line in enumerate(lines, 1):
        m_obj = re.match(r"^\s*export\s+const\s+([A-Za-z0-9_$]+)\s*(?::[^=]+)?=\s*\{", line)
        if m_obj and "=>" not in line and "function" not in line:
            in_exported_obj = m_obj.group(1)
            brace_depth = line.count("{") - line.count("}")
            if brace_depth <= 0:
                in_exported_obj = None
            continue
        if in_exported_obj:
            m_meth = OBJ_METHOD_FN.match(line)
            if m_meth and brace_depth == 1:
                full_name = f"{in_exported_obj}.{m_meth.group(1)}"
                if full_name not in seen_names:
                    exported_units.append({"name": full_name, "line": idx, "kind": "export object method"})
                    seen_names.add(full_name)
            brace_depth += line.count("{") - line.count("}")
            if brace_depth <= 0:
                in_exported_obj = None

    # `module.exports = { foo, bar }` multiline block
    for idx, line in enumerate(lines, 1):
        if MODULE_EXPORT_OBJ.match(line):
            j = idx - 1
            block_text = []
            depth = 0
            while j < len(lines):
                block_text.append(lines[j])
                depth += lines[j].count("{") - lines[j].count("}")
                if depth <= 0:
                    break
                j += 1
            joined = "\n".join(block_text)
            inner = joined[joined.find("{") + 1 : joined.rfind("}")]
            for token in re.findall(r"\b([A-Za-z0-9_$]+)\b", inner):
                if token in top_fns and token not in seen_names:
                    exported_units.append({"name": token, "line": top_fns[token], "kind": "module.exports = { fn }"})
                    seen_names.add(token)

    model_hooks = []
    if path.parent.name == "models":
        for idx, line in enumerate(lines, 1):
            if re.match(r"^\s+set\s*\(", line):
                attr = "unknown"
                # Attribute definitions sit at 6-space indent inside Model.init({ ... })
                for back in range(idx - 2, max(-1, idx - 25), -1):
                    ma = re.match(r"^\s{6}([A-Za-z0-9_$]+)\s*:\s*\{", lines[back])
                    if ma:
                        attr = ma.group(1)
                        break
                model_hooks.append({"name": f"{path.stem}.set({attr})", "line": idx, "kind": "model setter"})
            mh = re.search(r"\.addHook\(\s*['\"]([^'\"]+)['\"]", line)
            if mh:
                model_hooks.append({"name": f"{path.stem}.hook({mh.group(1)})", "line": idx, "kind": "model hook"})

    exported_names_simple = {u["name"].split(".")[0] for u in exported_units} | {u["name"] for u in exported_units}
    internal_helpers = [
        {"name": fn_name, "line": ln}
        for fn_name, ln in top_fns.items()
        if fn_name not in exported_names_simple
    ]

    return {
        "file": str(path.relative_to(JUICE_SHOP_ROOT)).replace("\\", "/"),
        "loc": len(lines),
        "exported_units": exported_units,
        "model_hooks": model_hooks,
        "internal_helpers": internal_helpers,
    }


def main():
    groups = {
        "routes/*.ts": sorted((JUICE_SHOP_ROOT / "routes").glob("*.ts")),
        "lib/*.ts": sorted((JUICE_SHOP_ROOT / "lib").glob("*.ts")),
        "models/*.ts": sorted((JUICE_SHOP_ROOT / "models").glob("*.ts")),
        "server.ts": [JUICE_SHOP_ROOT / "server.ts"],
        "lib/startup/*.ts (outside nyc.include)": sorted((JUICE_SHOP_ROOT / "lib" / "startup").glob("*.ts")),
    }

    summary = {}
    all_details = {}

    for group_name, files in groups.items():
        results = [analyze_file(f) for f in files if f.exists()]
        all_details[group_name] = results
        exp_count = sum(len(r["exported_units"]) for r in results)
        hook_count = sum(len(r["model_hooks"]) for r in results)
        helper_count = sum(len(r["internal_helpers"]) for r in results)
        zero_exp = [r["file"] for r in results if len(r["exported_units"]) == 0]
        summary[group_name] = {
            "files": len(results),
            "exported_units": exp_count,
            "model_setters_hooks": hook_count,
            "internal_top_helpers": helper_count,
            "files_with_0_exported_units": zero_exp,
        }

    nyc_groups = ["routes/*.ts", "lib/*.ts", "models/*.ts", "server.ts"]
    nyc_files = sum(summary[g]["files"] for g in nyc_groups)
    nyc_exported = sum(summary[g]["exported_units"] for g in nyc_groups)
    nyc_hooks = sum(summary[g]["model_setters_hooks"] for g in nyc_groups)

    print("=== SUMMARY BY GROUP ===")
    for g, s in summary.items():
        print(
            f"{g:40s} | files={s['files']:2d} | exported_units={s['exported_units']:3d} | model_hooks={s['model_setters_hooks']:2d} | helpers={s['internal_top_helpers']:2d}"
        )
        if s["files_with_0_exported_units"]:
            print(f"    -> 0 exported callable units: {s['files_with_0_exported_units']}")

    print("\n=== ROUTES/*.TS COMPLETE AUDIT (61 files) ===")
    for r in all_details["routes/*.ts"]:
        names = ", ".join(f"{u['name']}:L{u['line']}" for u in r["exported_units"])
        print(f"  {r['file']:38s} ({len(r['exported_units']):2d}) -> {names}")

    print("\n=== LIB/*.TS COMPLETE AUDIT (14 files) ===")
    for r in all_details["lib/*.ts"]:
        names = ", ".join(f"{u['name']}:L{u['line']}" for u in r["exported_units"])
        print(f"  {r['file']:38s} ({len(r['exported_units']):2d}) -> {names}")

    print("\n=== MODELS/*.TS SETTERS & HOOKS ===")
    for r in all_details["models/*.ts"]:
        if r["model_hooks"]:
            names = ", ".join(f"{h['name']}:L{h['line']}" for h in r["model_hooks"])
            print(f"  {r['file']:38s} ({len(r['model_hooks']):2d}) -> {names}")

    print("\n=== KEY SAMPLING METRICS ===")
    route_units = summary["routes/*.ts"]["exported_units"]
    print(f"1. Backend Route Handler Scope (routes/*.ts): {route_units} units -> 10 units = {10 / route_units * 100:.2f}%")
    print(f"2. Official nyc.include Scope (routes + lib + models + server): {nyc_exported} exported units -> 10 units = {10 / nyc_exported * 100:.2f}%")
    print(f"3. nyc.include + model setters/hooks: {nyc_exported + nyc_hooks} units -> 10 units = {10 / (nyc_exported + nyc_hooks) * 100:.2f}%")

    out_path = Path(r"C:\Users\doanm\.gemini\antigravity\scratch\juiceshop-btvn-testing\scripts\unit_inventory_v17.1.1.json")
    out_path.write_text(
        json.dumps({"summary": summary, "details": all_details}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"\nSaved full machine-readable inventory to: {out_path}")


if __name__ == "__main__":
    main()
