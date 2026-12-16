## merge-tags

merges pushed slips of several architectures under one tag.

### usage

build each architecture on its own runner and push it under its own tag, then merge them.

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
    strategy:
      matrix:
        arch: [amd64, arm64]
    runs-on: ubuntu-26.04${{ matrix.arch == 'arm64' && '-arm' || '' }}
    steps:
      - uses: actions/checkout@v7
      - uses: docker/login-action@v4
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: slipstage/actions/build-push@main
        with:
          arch: ${{ matrix.arch }}
          push: true
          tags: ghcr.io/owner/my-desktop:latest-${{ matrix.arch }}

  merge:
    needs: build
    runs-on: ubuntu-26.04
    steps:
      - uses: docker/login-action@v4
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: slipstage/actions/merge-tags@main
        with:
          tags: ghcr.io/owner/my-desktop:latest
          sources: |
            latest-amd64
            latest-arm64
```

### inputs

| input | description |
| --- | --- |
| `tags` | list of names to push the merged slip as, all in one repository |
| `sources` | list of tags or digests to merge, one for each architecture |

lists are separated by commas or new lines. the sources are in the same repository as `tags`, and each one says which architecture it's for, so their names are up to you.

the version that the sources share is always pushed as a tag too, so `ghcr.io/owner/my-desktop` alone is enough. if they share none, `tags` needs a tag.

### outputs

| output | description |
| --- | --- |
| `digest` | digest of the merged slip |
| `metadata` | names and digest of the merged slip, as json |

the workflow run's page also gets a summary of what was merged.
