# Federated Research Headquarters · v1.0.0 draft

HQ connects independently maintained projects, questions, documentary sources and recorded research evolution. It does not integrate runtimes or share authority, licenses or private data.

After localization and the observatory pass, tools/federated.py generates a deterministic multilingual index from validated nodes, relations, approved evolution records and the public document allowlist. Each locale has the same stable record IDs. Search uses NFKC, case normalization, conjunctive keywords, type filters and 24 results per batch. "/" focuses search. Graph node filtering uses registered neighbors, not inferred relations. Existing static navigation remains usable without JavaScript.

The federation path requires registered domain–question and question–project thematic relations, a project–evidence documentary relation and a validated evolution track. Documentary evidence does not verify proposed experiments. Timeline dates are recording dates, not event or discovery dates; release history links to CHANGELOG.

The v2 authoring template is separate from the v1 observatory schema. It supports private draft proposals only; actual results are null. A later reviewed publishing pipeline must validate measured evidence and pinned sources before any promotion. The blank example is not an experiment record.

The existing charter remains a draft; licensing and charter approval remain owner decisions. Roll back via reviewed revert of the PR and existing Pages deployment. The scoped recovery page remains unchanged. Browser, accessibility, performance and installed-PWA checks remain separate from unit tests.
