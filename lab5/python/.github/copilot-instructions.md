Follow `AGENTS.md` in the project root; it is the single set of rules for this repository.
Short version: read `docs/architecture/*.md` first; work Plan → Red → Green; run `uv run pytest`;
domain has no ORM and no public setters; CQRS handlers in `application`; ACL classes stay private in `infrastructure/acl`.
