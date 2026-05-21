from __future__ import annotations

import argparse
import pathlib
import sys
from dataclasses import dataclass


README_TEMPLATE = """# {project_name}

## What it is
{what_it_is}

## Why it exists
{why_it_exists}

## How to run
```bash
{how_to_run}
```

## Example
Input:
{example_input}

Output:
{example_output}

## Next steps
{next_steps}
"""


AI_PROMPT_TEMPLATE_EN = """You are helping me write a beginner-friendly GitHub repository README.

Write a README in Markdown with EXACT section headings:
- What it is
- Why it exists
- How to run
- Example
- Next steps

Project name:
{project_name}

What it is (1-2 sentences):
{what_it_is}

Why it exists (what I am practicing / problem I am solving):
{why_it_exists}

How to run (one command):
{how_to_run}

Example input (bullet list):
{example_input}

Example output (bullet list):
{example_output}

Next steps (checkbox list):
{next_steps}

Constraints:
- Keep it short and concrete.
- Use only UTF-8 plain characters (avoid smart quotes).
- In the Example section, keep inputs/outputs as bullet lists.
"""

AI_PROMPT_TEMPLATE_ZH = """你正在幫我把一個「新手友善」的 GitHub 專案寫成 README。

請用 Markdown 寫一份 README，並且「標題必須完全一致」(EXACT section headings)：
- What it is
- Why it exists
- How to run
- Example
- Next steps

Project name:
{project_name}

What it is（1-2 句話）:
{what_it_is}

Why it exists（我在練習什麼 / 想解決什麼問題）:
{why_it_exists}

How to run（只要一條命令）:
{how_to_run}

Example input（用項目符號）:
{example_input}

Example output（用項目符號）:
{example_output}

Next steps（用 checkbox 清單）:
{next_steps}

限制：
- 內容要短、具體、可操作。
- 請避免使用「智慧引號」等容易造成亂碼的符號（只用一般 ASCII 引號）。
- 在 Example 區塊中，input/output 一律用項目符號，不要用段落描述。
"""


@dataclass(frozen=True)
class InitArgs:
    target_dir: pathlib.Path
    project_name: str
    what_it_is: str
    why_it_exists: str
    how_to_run: str
    example_input: list[str]
    example_output: list[str]
    next_steps: list[str]
    overwrite: bool
    prompt_lang: str


def _as_bullets(items: list[str], *, checkbox: bool = False) -> str:
    if not items:
        return "- (TODO)"
    if checkbox:
        return "\n".join(f"- [ ] {item}" for item in items)
    return "\n".join(f"- {item}" for item in items)


def _default(value: str | None, fallback: str) -> str:
    if value and value.strip():
        return value.strip()
    return fallback


def _resolve_target_dir(target: str) -> pathlib.Path:
    path = pathlib.Path(target).expanduser()
    return path


def _write_text(path: pathlib.Path, content: str, *, overwrite: bool) -> None:
    if path.exists() and not overwrite:
        raise FileExistsError(f"Refusing to overwrite existing file: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _build_readme(args: InitArgs) -> str:
    return README_TEMPLATE.format(
        project_name=args.project_name,
        what_it_is=args.what_it_is,
        why_it_exists=args.why_it_exists,
        how_to_run=args.how_to_run,
        example_input=_as_bullets(args.example_input),
        example_output=_as_bullets(args.example_output),
        next_steps=_as_bullets(args.next_steps, checkbox=True),
    )


def _build_ai_prompt(args: InitArgs) -> str:
    template = AI_PROMPT_TEMPLATE_EN if args.prompt_lang == "en" else AI_PROMPT_TEMPLATE_ZH
    return template.format(
        project_name=args.project_name,
        what_it_is=args.what_it_is,
        why_it_exists=args.why_it_exists,
        how_to_run=args.how_to_run,
        example_input=_as_bullets(args.example_input),
        example_output=_as_bullets(args.example_output),
        next_steps=_as_bullets(args.next_steps, checkbox=True),
    )


def _parse_init_args(ns: argparse.Namespace) -> InitArgs:
    target_dir = _resolve_target_dir(ns.target_dir)
    project_name = _default(ns.name, target_dir.name or "My Project")
    what_it_is = _default(ns.what, "1-2 sentences.")
    why_it_exists = _default(ns.why, "What problem you wanted to solve / practice.")
    how_to_run = _default(ns.run, "<one command>")
    example_input = list(ns.example_input or [])
    example_output = list(ns.example_output or [])
    next_steps = list(ns.next_step or [])
    prompt_lang = str(getattr(ns, "prompt_lang", "en") or "en").strip().lower()
    if prompt_lang not in ("en", "zh"):
        raise SystemExit("--prompt-lang must be 'en' or 'zh'")

    return InitArgs(
        target_dir=target_dir,
        project_name=project_name,
        what_it_is=what_it_is,
        why_it_exists=why_it_exists,
        how_to_run=how_to_run,
        example_input=example_input,
        example_output=example_output,
        next_steps=next_steps,
        overwrite=bool(ns.overwrite),
        prompt_lang=prompt_lang,
    )


def cmd_init(ns: argparse.Namespace) -> int:
    args = _parse_init_args(ns)

    readme_path = args.target_dir / "README.md"
    prompt_path = args.target_dir / "docs" / "ai-prompt.md"

    readme_text = _build_readme(args)
    prompt_text = _build_ai_prompt(args)

    try:
        _write_text(readme_path, readme_text, overwrite=args.overwrite)
        _write_text(prompt_path, prompt_text, overwrite=args.overwrite)
    except FileExistsError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    print(f"Wrote: {readme_path}")
    print(f"Wrote: {prompt_path}")
    return 0


def cmd_print_prompt(ns: argparse.Namespace) -> int:
    args = _parse_init_args(ns)
    prompt_text = _build_ai_prompt(args)
    out = getattr(ns, "out", None)
    if out:
        out_path = pathlib.Path(str(out)).expanduser()
        _write_text(out_path, prompt_text, overwrite=True)
        print(f"Wrote: {out_path}")
        return 0
    sys.stdout.write(prompt_text)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="readme-seed",
        description="Generate a beginner-friendly README.md scaffold (plus an optional AI prompt).",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    init_p = sub.add_parser("init", help="Write README.md + docs/ai-prompt.md into a target folder.")
    init_p.add_argument("target_dir", help="Target folder (e.g. . or ./my-project).")
    init_p.add_argument("--name", help="Project name (default: folder name).")
    init_p.add_argument("--what", help="1-2 sentence description.")
    init_p.add_argument("--why", help="Motivation / practice goal.")
    init_p.add_argument("--run", help="One command to run the project.")
    init_p.add_argument("--example-input", action="append", help="Bullet item for Example input. Repeatable.")
    init_p.add_argument("--example-output", action="append", help="Bullet item for Example output. Repeatable.")
    init_p.add_argument("--next-step", action="append", help="Checkbox item for Next steps. Repeatable.")
    init_p.add_argument(
        "--prompt-lang",
        choices=["en", "zh"],
        default="en",
        help="Language for docs/ai-prompt.md instructions (README headings remain English).",
    )
    init_p.add_argument("--overwrite", action="store_true", help="Overwrite existing files.")
    init_p.set_defaults(func=cmd_init)

    prompt_p = sub.add_parser("prompt", help="Print an AI prompt to help fill a README.")
    prompt_p.add_argument("target_dir", nargs="?", default=".", help="Target folder name used for defaults.")
    prompt_p.add_argument("--name", help="Project name (default: folder name).")
    prompt_p.add_argument("--what", help="1-2 sentence description.")
    prompt_p.add_argument("--why", help="Motivation / practice goal.")
    prompt_p.add_argument("--run", help="One command to run the project.")
    prompt_p.add_argument("--example-input", action="append", help="Bullet item for Example input. Repeatable.")
    prompt_p.add_argument("--example-output", action="append", help="Bullet item for Example output. Repeatable.")
    prompt_p.add_argument("--next-step", action="append", help="Checkbox item for Next steps. Repeatable.")
    prompt_p.add_argument(
        "--prompt-lang",
        choices=["en", "zh"],
        default="en",
        help="Language for the prompt text (README headings remain English).",
    )
    prompt_p.add_argument(
        "--out",
        help="Write the prompt to a file instead of stdout (useful when your terminal shows mojibake).",
    )
    prompt_p.set_defaults(func=cmd_print_prompt, overwrite=False)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    ns = parser.parse_args(argv)
    return int(ns.func(ns))


if __name__ == "__main__":
    raise SystemExit(main())
