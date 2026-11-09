#!/usr/bin/env python3
"""Validate a ComfyUI API-format workflow JSON before it is queued.

Checks (structural only — this does NOT run the workflow and does NOT
prove GPU output; see workflows/README.md for what is still unproven):
- JSON parses; top level is a node map.
- Every input link ["<node_id>", <slot>] points at a node that exists.
- Every node's class_type is in the verified-class registry below
  (classes verified against the vendored city96/ComfyUI-GGUF node source
  and ComfyUI core sources, Oct 2026 — see ../workflows/comfyui-t4-runbook.md
  and ../../../../../cape-jones PULLIN-LOG provenance in ../README.md).
  An unknown class is a WARNING, not an error: ComfyUI custom nodes move
  fast, but an unknown class must be verified by hand before a GPU run.
- `_meta.models`, when present, is reported (the model files a run needs).

Usage: python3 validate_workflow.py <workflow.json> [--json]
Exit code: 0 = no errors (warnings allowed); 1 = structural errors.
Stdlib only.
"""
import argparse, json, sys

VERIFIED_CLASSES = {
    # city96/ComfyUI-GGUF (Apache-2.0, pinned commit in LICENSES.md)
    "UnetLoaderGGUF", "DualCLIPLoaderGGUF", "CLIPLoaderGGUF",
    # ComfyUI core
    "CLIPLoader", "VAELoader", "CLIPTextEncode", "LoadImage",
    "KSampler", "VAEDecode", "CreateVideo", "SaveVideo",
    "WanImageToVideo",  # ComfyUI core Wan node (sources: comfy/nodes_wan.py)
    # comfyui_controlnet_aux (Apache-2.0) — control-pass conditioning
    "AIO_Preprocessor", "DWPreprocessor", "OpenPosePreprocessor",
    "DepthAnythingPreprocessor",
    # ComfyUI core ControlNet
    "ControlNetLoader", "ControlNetApply", "ControlNetApplyAdvanced",
}


def validate(wf):
    errors, warnings = [], []
    if not isinstance(wf, dict):
        return ["top level is not a node map"], warnings, {}
    nodes = {k: v for k, v in wf.items() if not k.startswith("_")}
    links = 0
    for nid, node in nodes.items():
        if not isinstance(node, dict) or "class_type" not in node:
            errors.append(f"node {nid}: no class_type")
            continue
        ct = node["class_type"]
        if ct not in VERIFIED_CLASSES:
            warnings.append(f"node {nid}: class {ct!r} not in verified registry")
        for iname, val in (node.get("inputs") or {}).items():
            if isinstance(val, list) and len(val) == 2 and isinstance(val[1], int):
                links += 1
                if str(val[0]) not in nodes:
                    errors.append(
                        f"node {nid} input {iname}: link to missing node {val[0]!r}")
    meta = wf.get("_meta", {}) if isinstance(wf.get("_meta", {}), dict) else {}
    stats = {"nodes": len(nodes), "links": links,
             "classes": sorted({n.get("class_type") for n in nodes.values()
                                if isinstance(n, dict)}),
             "models": meta.get("models"), "name": meta.get("name")}
    return errors, warnings, stats


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("workflow")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    try:
        wf = json.load(open(args.workflow))
    except Exception as e:
        print(f"ERROR: cannot parse {args.workflow}: {e}")
        return 1
    errors, warnings, stats = validate(wf)
    if args.json:
        print(json.dumps({"file": args.workflow, "errors": errors,
                          "warnings": warnings, "stats": stats}, indent=1))
    else:
        print(f"Workflow: {args.workflow}")
        print(f"Name: {stats.get('name')}")
        print(f"Nodes: {stats['nodes']}  Links: {stats['links']}")
        print(f"Classes: {', '.join(c for c in stats['classes'] if c)}")
        if stats.get("models"):
            print("Models required:")
            for k, v in stats["models"].items():
                print(f"  - {k}: {v}")
        for w in warnings:
            print(f"WARNING: {w}")
        for e in errors:
            print(f"ERROR: {e}")
        print("Result:", "FAIL" if errors else "OK (structural; not a GPU run)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
