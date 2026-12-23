<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.svg">
    <img src="assets/banner-light.svg" alt="eqwitty. Which claims can you support? Trace the claim. Review the exact copy." width="900">
  </picture>
</p>

# Prepare Your Data Room

Decide what you can substantiate, what to request next and which documents to withhold. Start with the decision and the records you can inspect. A founder with an idea can leave with a short evidence plan. An operating business can reconcile claims across entities and prepare a proposed manifest for a named recipient.

**Resources** · [Methodology](methodology.md) · [Editable workpapers](templates/decision-record.md) · [Worked example](examples/worked-example.md)

Copy the [full prompt](prompts/website.md) into a private assistant and add your decision and available records. You can leave the version out. The assistant checks the latest published stable edition by default. If access or verification fails, it can still complete the supported work from the prompt and should explain the limits.

**Prompts** · [Copy the complete master prompt](prompts/master.md)

## Start here

Copy the [complete standalone prompt](prompts/master.md) into an authorized private session. Describe the decision, who will read the result and which materials you may use there. An internal-only description is enough to begin. For an assistant with repository access, use this shorter invocation.

```text
Use the GitHub repository
jagdeepisb/eqwitty-prepare-data-room.
Check the latest stable release unless I specify a revision. Verify its full commit and required files. If unavailable, disclose the gap and ask for the full offline prompt.
Read prompts/master.md and the files
it names at that revision. List gaps.
My decision, audience and cutoff:
[details].
My authorized sources:
[descriptions or materials].
Return the private registers and the
proposed manifest.
```

## Choose a starting point

| Your decision | Start with |
| --- | --- |
| What evidence should I collect before forming a company? | [Scope and request catalogue](catalogue.md) |
| Can I support the customer or revenue figure in my deck? | [Worked claim and cash reconciliation](examples/worked-example.md) |
| Which records could I prepare for a named reviewer? | [Approval and manifest workpapers](templates/decision-record.md) |
| Do matching totals hide posting errors? | [Reproduce a four-ticket comparison](examples/review-cycle.md) |
| Could separately approved items expose a restricted figure together? | [Package and revision worksheet](templates/review-cycle.md) |
| Can another reviewer reproduce the decision? | [Method and handoff](methodology.md) |

## What you receive

A private folder plan and six linked registers cover inventory, source evidence, claims, requests, approvals and the proposed manifest. The handoff identifies the wording you can use, the strongest contrary evidence, the decision owner and the event that would change the answer. A signed agreement, a reviewed file and a supported claim can each have a different disclosure status.

Keep completed records in owner-controlled storage outside Git. The founder retains authority over any actual investor package.

## Read offline

The [portable edition](editions/README.md) collects the methodology, examples, worksheets, source notes and copy-ready prompt in one HTML file. Open the HTML file from your downloaded copy. It opens locally.

## Use the files

[Open the offline reader](editions/index.html) · [Sources and limits](research/sources.md) · [How to verify this edition](RELEASE.md)

Download and extract the repository first. Keep your completed work in a separate private folder. The examples are fictional. Review the evidence, timing and assumptions before relying on a conclusion.

## Licensing

Original methodology, educational content, prompts and instructional templates use [CC BY 4.0](LICENSES/CC-BY-4.0.txt). Original code, scripts and automated tests use [MIT](LICENSES/MIT.txt). All rights reserved for Eqwitty branding, logos and visual identity. Fonts and other third-party material retain their own terms.

See the [licensing guide](LICENSE.md) for attribution and mixed files, and [notices](NOTICE.md) for credits and third-party rights.

**eqwitty.** · [tryeqwitty.com](https://tryeqwitty.com)

## Version and disclosure controls

A signed approval covers copy A for one buyer. A revised copy B has a different fingerprint. Hold B until reviewed. Retire A when B supersedes it. An index entry never grants access.

Use this fictional check before relying on the editable [decision record](templates/decision-record.md). The [automated example](tests/test_decision_check.py) shows the inputs and expected result.
