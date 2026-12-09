# 0001: Discriminated Option Demo in Its Own Command

- **Status:** Accepted
- **Date:** 2026-12-09

## Context

The plan for flowscripter/pluggable-io-framework#18 (WP5) put the discriminated `shape` option in `demo:arg-parsing` as an optional option, so the existing `arg-parsing` scenario keeps passing. The framework prompts only for arguments that are missing and required: an optional option that is absent is never prompted, so an optional `shape` can't show the prompt flow (spec AC 20). Making it required in `arg-parsing` would break the existing scenario and usage examples. Spec AC 19 allows a new command.

## Decision

The discriminated option lives in a new `demo:discriminated` command, where `shape` is required. Its discriminator `kind` selects a simple group `circle` (a number) or a complex group `rectangle` (`width` and `height` required, `label` optional with default `box`). `demo:arg-parsing` is unchanged.

## Consequences

Running `demo:discriminated` without arguments in a terminal shows the prompt flow, and the command line form is shown by its usage examples. `demo:arg-parsing` no longer demonstrates every argument kind in one command.
