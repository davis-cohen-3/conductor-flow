# Locate Active Spec

The branch name IS the spec folder name. To find the active spec:

```bash
BRANCH=$(git branch --show-current)
SPEC_DIR="specs/${BRANCH}"
```

- If `specs/${BRANCH}/` exists → that's the active spec
- If it doesn't exist → fall back to `specs/_general/` (create if needed)
- If on `main`/`master` → no active spec, ask the user what they're working on

All spec-dependent skills use `${SPEC_DIR}` to reference files within the active spec folder.
