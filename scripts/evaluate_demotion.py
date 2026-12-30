import json
import os
import urllib.request


def evaluate_skill(skill: dict) -> dict | None:
    e_cost = (
        skill["c_sys1"]
        + skill["p_sys2"] * skill["c_container"]
        + skill["p_hitl"] * skill["c_review"]
        + skill["p_fail"] * skill["c_rework"]
        + skill["amortized_gov_cost"]
    )
    breach_windows = skill.get("consecutive_breach_windows", 0)
    over_budget = e_cost >= skill["c_baseline"] or skill["p95_ms"] > skill["p95_sla_ms"]
    override_spike = skill["hitl_override_rate"] > skill["max_override_rate"]

    if skill.get("tier") == "governed-org" and (over_budget or override_spike):
        breach_windows += 1
    else:
        breach_windows = 0

    if breach_windows >= skill.get("consecutive_breach_threshold", 2):
        return {
            "skill": skill["name"],
            "version": skill["version"],
            "tier": "personal-lab-draft-only",
            "reason": "auto-demotion: consecutive SLA/override/cost breach",
            "revoke_external_writes": True,
        }
    return None


def main() -> None:
    telemetry_url = os.environ.get("WORKBENCH_TELEMETRY_URL", "").strip().rstrip("/")
    registry_api = os.environ.get("SKILL_REGISTRY_API", "").strip().rstrip("/")
    token = os.environ.get("SKILL_REGISTRY_TOKEN", "").strip()

    if not telemetry_url or not registry_api or not token:
        print(
            "Skipping demotion evaluation: WORKBENCH_TELEMETRY_URL, "
            "SKILL_REGISTRY_API, or SKILL_REGISTRY_TOKEN is not configured."
        )
        return

    req = urllib.request.Request(
        f"{telemetry_url}/v1/skills/telemetry?window=30m&lookback=2",
        headers={"Authorization": f"Bearer {token}"},
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        skills = json.loads(resp.read().decode("utf-8"))

    for skill in skills:
        payload = evaluate_skill(skill)
        if not payload:
            continue
        demote_req = urllib.request.Request(
            f"{registry_api}/v1/skills/demote",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {token}",
            },
            method="POST",
        )
        urllib.request.urlopen(demote_req, timeout=15)


if __name__ == "__main__":
    main()
