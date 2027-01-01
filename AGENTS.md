# Instructions for coding agents

[docs/README.md](docs/README.md) is the documentation index. It names the one document that owns each topic, and says which documents exist and when a planned one is created.

## Before implementing a feature

1. Open the index and list the existing documents that own the topics you will touch: architecture, engineering standards, and the service you are changing.
2. Read each of them.
3. If a service has no documents yet, stop and propose them. They are written and approved before its code.

You are ready when you can name the requirement you are implementing and the document that states it.

## While implementing

- Build only what the current task asks for.
- Treat a decision as approved only when an existing document records it or the user confirms it. A name in the planned structure is not an approval.
- When a task needs an unapproved decision, or two documents disagree, stop and ask. Give the options and recommend one.
- To change an approved architectural decision, propose the change and wait for approval before writing code that depends on it.

## After implementing

1. Update the owning document for every behaviour, contract or rule you changed.
2. Follow the [documentation rules](docs/README.md#documentation-rules) before adding, moving or removing a document.
3. Report what changed, which documents you updated, which tests you ran with their results, and any decision that still needs approval.
