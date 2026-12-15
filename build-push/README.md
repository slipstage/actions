## build-push

builds a slip from `slipstage.yaml` and pushes it to a registry.

### usage

```yaml
name: slip

on:
  push:
    branches: [main]

permissions:
  contents: read
  packages: write

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: docker/login-action@v4
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: slipstage/actions/build-push@main
        with:
          push: true
          tags: |
            ghcr.io/owner/my-desktop:latest
            ghcr.io/owner/my-desktop:1.0
```

### inputs

| input | default | description |
| --- | --- | --- |
| `workdir` | `.` | folder with the `slipstage.yaml` |
| `engine` | `docker` | container engine to build with, `docker` or `podman` |
| `registry` | `ghcr.io` | registry that base images come from |
| `no-cache` | `false` | build without the cache |
| `push` | `false` | push the slip |
| `tags` | | list of names to push the slip as, separated by commas or new lines |

a name in `tags` without a tag, such as `ghcr.io/owner/my-desktop`, takes the version in `slipstage.yaml`, or `latest` if there is none.

### outputs

| output | description |
| --- | --- |
| `slip` | path of the slip |
| `digest` | digest of the pushed slip |
| `metadata` | names and digest of the pushed slip, as json |

`digest` and `metadata` are empty without a push. the workflow run's page also gets a summary of what was built and pushed.

### development

```shell
uv sync
uv run ruff check .
uv run mypy
uv run pytest
```
