"""Parse JUnit XML reports and print a combined test summary."""
import xml.etree.ElementTree as ET
import os
import sys

REPORTS = {
    "API Tests": "reports/api_results.xml",
    "UI Tests":  "reports/ui_results.xml",
}


def parse_junit(path):
    if not os.path.exists(path):
        return None
    tree = ET.parse(path)
    root = tree.getroot()
    suite = root if root.tag == "testsuite" else root.find("testsuite")
    if suite is None:
        return None
    return {
        "tests":    int(suite.attrib.get("tests", 0)),
        "failures": int(suite.attrib.get("failures", 0)),
        "errors":   int(suite.attrib.get("errors", 0)),
        "skipped":  int(suite.attrib.get("skipped", 0)),
        "time":     float(suite.attrib.get("time", 0)),
    }


def main():
    total = {"tests": 0, "failures": 0, "errors": 0, "skipped": 0, "time": 0.0}
    print("\n" + "=" * 60)
    print("  TEST EXECUTION SUMMARY")
    print("=" * 60)

    all_passed = True
    for name, path in REPORTS.items():
        stats = parse_junit(path)
        if stats is None:
            print(f"  {name}: report not found at {path}")
            continue

        passed = stats["tests"] - stats["failures"] - stats["errors"] - stats["skipped"]
        status = "PASS" if (stats["failures"] + stats["errors"]) == 0 else "FAIL"
        if status == "FAIL":
            all_passed = False

        print(f"\n  [{status}] {name}")
        print(f"    Total:    {stats['tests']}")
        print(f"    Passed:   {passed}")
        print(f"    Failed:   {stats['failures']}")
        print(f"    Errors:   {stats['errors']}")
        print(f"    Skipped:  {stats['skipped']}")
        print(f"    Duration: {stats['time']:.2f}s")

        for k in total:
            total[k] += stats[k]

    total_passed = total["tests"] - total["failures"] - total["errors"] - total["skipped"]
    print("\n" + "-" * 60)
    print(f"  TOTAL: {total['tests']} tests | "
          f"{total_passed} passed | "
          f"{total['failures']} failed | "
          f"{total['errors']} errors | "
          f"{total['skipped']} skipped")
    print(f"  Duration: {total['time']:.2f}s")
    print("=" * 60 + "\n")

    sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
