import glob
import re
import sys
import yaml


def main() -> int:
    errors: list[str] = []
    paths = sorted(glob.glob("skills/**/SkillManifest.yaml", recursive=True))
    if not paths:
        print("No SkillManifest.yaml files found", file=sys.stderr)
        return 1

    for path in paths:
        with open(path, encoding="utf-8") as handle:
            doc = yaml.safe_load(handle) or {}

        spec = doc.get("spec", {})
        exec_cfg = spec.get("execution", {})
        gw = spec.get("gatewayContract", {})
        mut = gw.get("mutationPolicy", {})
        learn = spec.get("learning", {})

        if exec_cfg.get("secrets") not in (None, []):
            errors.append(f"{path}: container secrets must be empty")
        if exec_cfg.get("networkMode") != "default-deny":
            errors.append(f"{path}: networkMode must be default-deny")
        if exec_cfg.get("scope") not in ("per-task", "per-session"):
            errors.append(f"{path}: scope must be per-task or per-session")

        image = str(exec_cfg.get("image", ""))
        if not image or re.search(r":latest$", image):
            errors.append(f"{path}: image must be pinned and non-latest")

        denied = set(gw.get("deniedTools", []))
        for forbidden in ("admin_*", "delete_*"):
            if forbidden not in denied:
                errors.append(f"{path}: missing {forbidden} in deniedTools")

        if mut.get("failClosed") is not True:
            errors.append(f"{path}: mutationPolicy.failClosed must be true")
        if not mut.get("idempotencyHeader"):
            errors.append(f"{path}: missing mutationPolicy.idempotencyHeader")
        if not mut.get("auditSink"):
            errors.append(f"{path}: missing mutationPolicy.auditSink")

        if learn.get("redactBeforeMining") is not True:
            errors.append(f"{path}: learning.redactBeforeMining must be true")
        if learn.get("autoPromotePolicy") is not False:
            errors.append(f"{path}: learning.autoPromotePolicy must be false")

        insp = set(exec_cfg.get("outputInspection", []))
        for req in ("dlp", "schema", "secret-scan"):
            if req not in insp:
                errors.append(f"{path}: missing {req} in outputInspection")

    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1

    print(f"Validated {len(paths)} skill manifest(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
