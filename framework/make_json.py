import json
import re
from datetime import datetime
from pathlib import Path

FRAMEWORK_DIR = Path(__file__).resolve().parent
FRAMEWORK_PATTERN = re.compile(r"LLMevalmonitorframework_v([0-9]+\.[0-9]+\.[0-9]+)\.xlsx")


def find_framework(directory=FRAMEWORK_DIR):
    """Return (path, version) of the single framework spreadsheet in `directory`.

    The version is read from the file name, for example
    LLMevalmonitorframework_v0.2.2.xlsx -> "0.2.2", so a new version only
    needs the renamed spreadsheet, not an edit to this script.
    """
    matches = []
    for path in Path(directory).iterdir():
        found = FRAMEWORK_PATTERN.fullmatch(path.name)
        if found and path.is_file():
            matches.append((path, found.group(1)))
    if not matches:
        raise FileNotFoundError(
            f"No LLMevalmonitorframework_v<major.minor.patch>.xlsx found in {directory}"
        )
    if len(matches) > 1:
        names = ", ".join(sorted(path.name for path, _ in matches))
        raise ValueError(f"Expected one framework spreadsheet, found {len(matches)}: {names}")
    return matches[0]


upper_column_name_map = {
    "Meta": "Meta",
    "Considerations": "Considerations",
    "Monitoring Plan": "Monitoring",
    "Update/Retirement Plan": "UpdateRetire",
}

lower_column_name_map = {
    "Group": "Group",
    "Dimension": "Dimension",
    "Before monitoring": "Setup",
    "Action at monitoring time": "Action",
    "Rationale": "Rationale",
    "Frequency": "Frequency",
    "When to Update": "Update",
    "When to Retire": "Retire",
    "How to Update": "Update",
    "How to Retire": "Retire",
}

group_map = {
    "Suitability in Context": "sic",
    "Wider Impact": "wi",
    "Quantifiable Changes": "qc",
}

terms_output_location = FRAMEWORK_DIR.parent / "data" / "terms.json"


def main():
    import pandas as pd

    framework_location, version = find_framework()

    df = pd.read_excel(
        framework_location,
        header=[0, 1]
    )

    df.columns = (
        upper_column_name_map[col[0]].lower()
        + lower_column_name_map[col[1]] for col in df.columns
    )

    df["termCode"] = (
        df.metaGroup.apply(lambda x: group_map[x])
        + "-"
        + df.metaDimension.apply(
            lambda x: x.lower().strip().replace(" ", "-").replace("--", "")
        )
    )

    df = df.map(
        lambda x: (
            x.replace("\n\n", "\n")
            .replace("\n", "<br>")
            .replace('"', "'")
        )
    )
    df = df.sort_values(by="metaDimension", axis=0).reset_index(drop=True)

    write_date = datetime.now().strftime("%Y-%m-%d")

    terms_json_out = json.loads(
        '{"terms": '
        + df.to_json(orient="records")
        + f', "version": "{version}", "lastUpdated": "{write_date}"'
        +  "}"
    )

    with open(terms_output_location, "w", encoding="utf-8") as file:
        json.dump(terms_json_out, file, indent=4, ensure_ascii=False)

    print(f"JSON file written to {terms_output_location} with {len(df)} terms (framework v{version}).")


if __name__ == "__main__":
    main()
