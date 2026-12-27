# Documentation

`architecture/` explains how things work, `guides/` how to do them, `decisions/` why they are so. The rules are in [AGENTS.md](../AGENTS.md).

## Architecture

- [Overview](architecture/overview.md): layers, who may import whom, a command end to end
- [Errors, logs and traces](architecture/observability.md): codes, exit codes, what never leaves

## Guides

- [Local development](guides/local-development.md): install, run, check, build the image
- [Adding a feature](guides/adding-features.md): from the domain to the command

## Decisions

- [0001](decisions/0001-hexagonal-core.md) Hexagonal core
- [0002](decisions/0002-one-uv-project.md) One uv project, pinned
- [0003](decisions/0003-checks-instead-of-conventions.md) Checks instead of conventions, at the strictest setting
- [0004](decisions/0004-nothing-about-the-product.md) Nothing about the product

A new one starts from [the template](decisions/template.md), takes the next number and gets a line here. A decision that changes is not rewritten: write the new one and mark the old one as replaced.
