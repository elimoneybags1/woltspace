"""Deep-merge a Hermes base config with woltspace's own keys.

woltspace keys win on conflict. Lists are replaced wholesale by woltspace
(the base layer never appends to them). Secrets are never touched here: they
reach Hermes through the environment only, never through this file.

Usage:
    wheres_merge.py <base-config.yaml> <woltspace-config.yaml> <out-config.yaml> [--model <model>]

The base may be a profile directory: then its config.yaml is used. When
--model is given, model.default is set to it (woltspace key wins over base).
"""

from __future__ import annotations

import sys
from pathlib import Path


def load_yaml(text: str) -> dict:
    try:
        import yaml  # type: ignore
    except ImportError as exc:  # pragma: no cover - optional dep path
        raise SystemExit(
            "whermes: base config merge needs PyYAML (pip install pyyaml)"
        ) from exc
    data = yaml.safe_load(text) or {}
    if not isinstance(data, dict):
        raise SystemExit("whermes: base config must be a YAML mapping")
    return data


def deep_merge(base: dict, overlay: dict) -> dict:
    """Recursively merge overlay into base; overlay wins on conflict."""
    out = dict(base)
    for key, value in overlay.items():
        if (
            key in out
            and isinstance(out[key], dict)
            and isinstance(value, dict)
        ):
            out[key] = deep_merge(out[key], value)
        else:
            out[key] = value
    return out


def dump_yaml(data: dict) -> str:
    import yaml  # type: ignore

    return yaml.safe_dump(data, sort_keys=False, default_flow_style=False)


def main() -> int:
    args = sys.argv[1:]
    model = None
    if "--model" in args:
        i = args.index("--model")
        model = args[i + 1]
        args = args[:i] + args[i + 2:]
    base_path, overlay_path, out_path = (Path(a) for a in args)

    if base_path.is_dir():
        base_path = base_path / "config.yaml"
    base = load_yaml(base_path.read_text())
    overlay = load_yaml(overlay_path.read_text())
    merged = deep_merge(base, overlay)
    if model is not None:
        merged["model"] = dict(merged.get("model") or {})
        merged["model"]["default"] = model
    out_path.write_text(dump_yaml(merged))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
