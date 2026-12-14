import argparse
import json
from datetime import datetime
from pathlib import Path
from jinja2 import Environment, FileSystemLoader


def format_date(value: str | None) -> str:
    if not value:
        return "Present"
    for fmt in ("%Y-%m-%d", "%Y-%m", "%Y"):
        try:
            dt = datetime.strptime(str(value).strip(), fmt)
            return dt.strftime("%b %Y") if fmt != "%Y" else dt.strftime("%Y")
        except ValueError:
            continue
    return str(value)


def normalize_resume(raw: dict) -> dict:
    data = dict(raw)
    basics = data.setdefault("basics", {})
    basics.setdefault("image", basics.get("picture", ""))
    basics.setdefault("url", basics.get("website", ""))

    for job in data.get("work", []):
        job.setdefault("name", job.get("company", ""))
        job.setdefault("url", job.get("website", ""))

    for pub in data.get("publications", []):
        pub.setdefault("url", pub.get("website", ""))

    for edu in data.get("education", []):
        edu.setdefault("score", edu.get("gpa", ""))

    for section in ("work", "skills", "education", "awards", "publications", "interests", "languages"):
        data.setdefault(section, [])

    return data


def build_cv(json_path: Path, template_path: Path, out_html: Path) -> None:
    resume_data = normalize_resume(json.loads(json_path.read_text(encoding="utf-8")))

    env = Environment(
        loader=FileSystemLoader(str(template_path.parent)),
        autoescape=True,
    )
    env.filters["format_date"] = format_date

    template = env.get_template(template_path.name)
    html_output = template.render(**resume_data)

    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html_output, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Render Resume JSON using the Elegant Jinja2 template.")
    parser.add_argument("--json", required=True, type=Path, help="Path to resume.json")
    parser.add_argument("--template", default=Path("elegant_cv.html"), type=Path, help="Path to elegant_cv.html")
    parser.add_argument("--out-html", default=Path("dist/cv.html"), type=Path, help="Output HTML path")
    args = parser.parse_args()

    build_cv(args.json, args.template, args.out_html)