## actions

github actions for [slipstage](https://github.com/slipstage/slipstage).

- [build-push](build-push): builds a slip and pushes it to a registry
- [merge-tags](merge-tags): merges pushed slips of several architectures under one tag

### development

the actions are one python package, in `src/actions`:

- `cli.py`: the `build-push-action` and `merge-tags-action` commands that the `action.yml` files call
- `scripts`: what each action does
- `inputs`: what each action takes

```shell
uv sync
uv run ruff check .
uv run mypy
uv run pytest
```
