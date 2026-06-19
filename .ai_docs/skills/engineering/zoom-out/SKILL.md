---
name: zoom-out
description: Tell the agent to zoom out and give broader context or a higher-level perspective. Use when you're unfamiliar with a section of code or need to understand how it fits into the bigger picture.
disable-model-invocation: true
---

I don't know this area of code well. Go up a layer of abstraction. Give me a map of all the relevant modules and callers, using the project's domain glossary vocabulary.

Return:

- A short domain-level summary.
- The key modules and what each owns.
- The main callers and data/control flow.
- Public interfaces worth reading first.
- Unclear terms or assumptions to verify with the user.
