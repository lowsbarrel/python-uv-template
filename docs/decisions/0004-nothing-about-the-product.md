# 0004 Nothing about the product

Status: accepted

## Context

A bot, a client library, a worker and an API share a shape, a way to fail, a way to be observed and a set of checks. They do not share a database, a web framework or a scheduler. A template that ships those is quick to demo and slow to own: each product deletes the parts that do not fit and keeps the rest without having chosen it.

## Decision

- **The template holds structure, tooling, checks, logs, traces and docs.** It has one feature, `health`, because the layers need one real example.
- **It ships no database, web framework, identity, scheduler or bot.** `AGENTS.md` ("Building on it") says where each goes.
- **It names no vendor.** Traces go to any OTLP collector.

## Consequences

- The first feature of a product costs a decision or two that a bigger template would have taken.
- A change belongs in the template only when every kind of product would keep it.
