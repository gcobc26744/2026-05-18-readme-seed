# README Seed

## What it is
A tiny Python CLI that generates a beginner-friendly `README.md` scaffold (and an optional AI prompt) for any folder.

## Why it exists
Writing good READMEs is a high-leverage habit, but it is easy to procrastinate. This tool makes it a 30-second step.

## How to run
```bash
python src/readme_seed.py init . --name "My Project"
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
- [ ] Add `--lang zh` to generate bilingual headings

