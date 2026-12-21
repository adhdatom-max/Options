# Agent instructions

Follow [AI_POLICY.md](AI_POLICY.md). Work only within the approved task and repository. Verify generated output, disclose limitations and preserve research-only semantics. Do not access live caches, credentials, upstream private databases, paid APIs or production services without approval. Do not autonomously submit hackathon entries, merge, deploy or publish releases. Escalate to @adhdatom-max.

## Scope boundaries

Stay within the approved files and task. Ask @adhdatom-max for written approval before expanding scope or changing sensitive areas such as permissions, CI workflows or deployment settings. Never commit secrets.

Treat `research/status.json`, research outputs and caches as generated files. Keep them out of commits. Use synthetic fixtures for tests. Paid API calls, access to private databases and changes to production require prior owner approval.

## Build and test commands

Run these offline checks from the repository root before submission.

**Build / syntax check:** Run `python3 -m compileall -q .` to check Python compilation. Exclude generated `__pycache__` directories from commits.

**Test commands**

```sh
python3 -m unittest discover -v
```

**Lint and type checking:** This offline checklist requires no separate lint or type-check command. Do not report either as passed based on compilation or tests alone.

## Generated output

A human must verify AI-generated output before submission. Review the full diff, check claims against sources and record test results in the pull request. Follow the [contribution rules](CONTRIBUTING.md).
