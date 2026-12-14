import argparse
import json
from pathlib import Path


def enforce(report: Path) -> int:
    try:
        data = json.loads(report.read_text(encoding="utf-8"))
        results = data["Results"]
        if data["SchemaVersion"] != 2 or not isinstance(results, list) or not results:
            raise ValueError("expected a Trivy v2 report with at least one result")
        critical = [
            finding["VulnerabilityID"]
            for result in results
            for finding in (result.get("Vulnerabilities") or [])
            if finding["Severity"] == "CRITICAL"
        ]
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"BLOCK: invalid vulnerability report ({error})")
        return 2
    if critical:
        print(f"BLOCK: {len(critical)} critical finding(s): {', '.join(critical)}")
        return 1
    print("PASS: no critical findings in the image report")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Block image publication on critical findings.")
    parser.add_argument("report", type=Path)
    raise SystemExit(enforce(parser.parse_args().report))
