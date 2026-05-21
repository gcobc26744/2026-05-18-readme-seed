# README Seed

## What it is
A tiny Python CLI that generates a beginner-friendly `README.md` scaffold (and an optional AI prompt) for any folder.

## Why it exists
Writing good READMEs is a high-leverage habit, but it is easy to procrastinate. This tool makes it a 30-second step.

## How to run
```bash
python src/readme_seed.py init . --name "My Project"
```

To generate a Chinese instruction version of `docs/ai-prompt.md` (while keeping README headings in English for compatibility with `readme-doctor`):

```bash
python src/readme_seed.py init . --name "My Project" --prompt-lang zh
```

If your terminal can't display Chinese (mojibake), write the prompt to a file:

```bash
python src/readme_seed.py prompt . --name "My Project" --prompt-lang zh --out .\\docs\\ai-prompt.zh.md
```

If you're on Windows PowerShell and want UTF-8 output, you can run this once per session:

```powershell
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
```

## Example
Input:
- A folder (existing or new)
- Optional flags like `--what`, `--why`, `--run`

Output:
- `README.md`
- `docs/ai-prompt.md`

## Next steps
- [ ] Add a `--check` mode that validates the generated README with `readme-doctor`
- [ ] Add `--lang zh` to generate bilingual headings (and update `readme-doctor` to support it)
