# Project Plain-Writing Guide

Copy this file to `PLAIN-WRITING.md` in your project root and edit it.
The AI reads the Markdown sections for voice and terms. `check_style.py` reads the `plain-writing` JSON block below.

## Voice

- Write in active voice, addressed to "you".
- Keep product and API names exact as listed below.

## Terms

- Use `workspace` instead of `project folder`.
- Avoid internal code names in user-facing text.

## Writing samples

<!-- The AI imitates the samples in this section instead of the shipped examples. The pair below is inside this comment, so it is not a sample yet. To add one, copy the Bad and Good lines below the comment and rewrite them in the language you write in. A full paragraph you wrote yourself works too.

**Bad:** In order to view your invoices, navigate to the billing area.

**Good:** To see your invoices, open **Billing**.
-->

## Checker settings

`allow` exempts a shipped phrase, matched as a whole entry. A phrase in your own `banned` list stays banned.

```plain-writing
{
  "default_lang": "en",
  "default_type": "api-design",
  "terms": [
    "rate limit",
    "idempotency key"
  ],
  "banned": [
    "synergy",
    "best-in-class"
  ],
  "allow": [
    "robust"
  ],
  "limits": {
    "api-design": {
      "sentence": 22,
      "paragraph": 3
    }
  }
}
```
