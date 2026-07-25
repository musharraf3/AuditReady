# AuditReady — a RADV exposure simulator for the annual-audit era

**CMS now audits every eligible Medicare Advantage contract every year, with extrapolation — and reviews records with AI-assisted tools of its own. This little simulator turns that new reality into two numbers a CFO and a compliance officer both understand: your exposure without a pre-submission documentation review, and your exposure with one.**

100% Python standard library · zero dependencies · zero API calls · MIT

---

## The new reality

In 2025 CMS announced it would audit **all eligible MA contracts annually** (roughly 550, up from about 60 a year), clear the 2018–2024 backlog, expand its coder workforce from 40 to ~2,000, sample 35–200 records per contract, **extrapolate** findings across the contract's payment — and use AI-enabled tools to support its reviewers, with certified human coders making final determinations. The PY2020 wave began in February 2026, and the machine is fully spun up heading into 2027.

I think this is good for Medicare. Scrutiny that returns unsupported payment strengthens the program everyone depends on. The interesting question for a plan is no longer *whether* the audit letter comes — it comes every year — but whether your evidence is ready before it does. The auditor already has AI. The honest, symmetric response is to point AI at your own submissions first.

## What the simulator does

```bash
git clone https://github.com/musharraf3/auditready.git
cd auditready
python -m auditready --html dashboard.html
```

It builds a synthetic MA contract (20,000 enrollees, ~33,000 HCC diagnoses, some percentage of them lacking chart support — you pick), runs a RADV-style audit (sample, error rate, extrapolation), then re-runs the identical audit after a **pre-submission AI-assisted review**: an automated pass flags likely-unsupported codes at a recall and precision you choose, every flag goes to a human coder, and confirmed problems are corrected or deleted *before* submission. Same contract, same audit sample, one difference.

Default assumptions produce this picture — and every one of them is a flag you can change:

![AuditReady dashboard: $12.9M extrapolated recoupment without review vs $2.8M with an AI-assisted pre-submission review — $10.2M avoided for ~706 coder-hours](docs/dashboard.png)

Run `python -m auditready --help` and argue with the model by running it:

```bash
python -m auditready --unsupported 0.04 --recall 0.9 --precision 0.75
```

## What I'm proposing (the short version)

Not a product — a posture. Risk-adjustment integrity in the annual-audit era means: every submitted diagnosis should be linked to the documentation that supports it; an AI pass should read charts the way the auditor's reviewers will and flag what's weak; humans decide every flag; unsupported codes get fixed or deleted proactively, whether or not an audit ever samples them. The AI's job is finding; the honesty is structural. The deeper methodology (how you verify documentation support reliably, and how you evaluate that verification) is a bigger topic than a README — this repo exists to start the conversation about whether the posture is right.

## Honest limits

This is a discussion model, not an actuarial one: flat base rate, constant demographic RAF, uniform unsupported probability, simplified single-year extrapolation, no appeals process, no fees, no coding-intensity or model-version effects. The synthetic HCC catalog is loosely shaped like common chronic-condition weights but is **not** the CMS-HCC model. Real RADV methodology has details this deliberately ignores. If you know those details better than I do, that's exactly the comment I'm hoping for.

## Responsible use

All data is synthetic; no real member, plan, claims, or payment information exists anywhere in this repository. Nothing here is actuarial, legal, compliance, or coding advice, and nothing here helps anyone game an audit — the only strategy this tool models is *submitting supported codes and fixing unsupported ones*, which is not a loophole; it's the rule.

## Author

**Musharraf Shaikh** — healthcare data professional writing about transparent AI for US healthcare. [LinkedIn](https://www.linkedin.com/in/musharraf-shaikh/)

Weekend Builds in Healthcare AI · #5 (see [#1 FirstPass](https://github.com/musharraf3/firstpass-prior-auth) · [#2 ClearAnswer](https://github.com/musharraf3/clearanswer) · [#3 RightCall](https://github.com/musharraf3/rightcall) · [#4 StayCovered](https://github.com/musharraf3/StayCovered)). Built with Claude Fable 5 in Claude Cowork.

*Personal project. Views and code are my own — not affiliated with, endorsed by, or based on any employer's data, processes, or systems.*

MIT License — see [LICENSE](LICENSE).
