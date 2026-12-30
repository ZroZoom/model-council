# Model Council

**One question. Separate answers. A decision you can check.**

A skills-only plugin from ZroZoom AI for ChatGPT and Codex. Version **0.1.0** helps you collect independent opinions, question the evidence behind them and write a decision brief that keeps disagreements visible.

[Try the worked example](examples/workshop.md) · [Po polsku](#po-polsku) · [Review checks](tests/behaviour.md)

## Pick a starting point

| Skill | Use it when… | What you get |
| --- | --- | --- |
| [council](plugins/model-council/skills/council/SKILL.md) | You have a decision and need separate opinions | One brief to reuse in fresh sessions and a record of the answers received |
| [challenge](plugins/model-council/skills/challenge/SKILL.md) | You have a claim, one answer or several conflicting reports | The strongest objection, evidence gaps and a check that could settle each important claim |
| [synthesis](plugins/model-council/skills/synthesis/SKILL.md) | You have enough material to brief a decision maker | A conditional recommendation, dissent, source limits and the next human decision |

Use any skill on its own. For a complete review, use all three in order. A third answer that never arrived stays missing.

## Install from a local checkout

Use a Codex CLI with plugin support. From the root of a reviewed checkout, run these commands to add the local marketplace and install the plugin.

```sh
codex plugin marketplace add .
codex plugin add model-council@zrozoom
codex plugin list --marketplace zrozoom
```

Open a new session and pick `model-council:council`, `model-council:challenge` or `model-council:synthesis` in the skill picker. If the plugin is still in review, check out the PR branch before installing. The plugin folder is [plugins/model-council](plugins/model-council). ChatGPT availability depends on the client and workspace. This repository provides a local marketplace and does not imply a listing in a public plugin directory.

## Try it in five minutes

1. Select **council** and ask “Should we book a bigger workshop room? Give me one brief to run in three fresh conversations. Don't send anything.”
2. Supply the decision criteria and the two public facts from the [sample](examples/workshop.md). Run the same brief separately, or paste the sample answers with their labels. Do not copy one answer into another session.
3. Select **challenge** and ask “Which assumption could make both answers wrong? Give me the shortest check.”
4. Select **synthesis** and ask “Write a decision brief. Keep the missing response visible and tell me what would reverse your recommendation.”

## What runs where

The installed package contains a manifest and three Markdown skills. It includes no server, executable hook, provider connection or model subscription. It cannot grant access to additional models. By default, you carry the brief and answers between sessions. A host with an explicitly authorized delegation tool can perform the handoff.

Your chat still uses its host model. Information you paste is handled by that service. Check the recipients, costs and data policy before sharing a brief. Use redacted or synthetic material for a first run. Agreement among models does not verify a fact.

## Po polsku

Wybierz **council** i wpisz „Przygotuj jedno pytanie dla trzech niezależnych rozmów. Niczego nie wysyłaj”. Wklej odpowiedzi z oznaczeniami A, B i C. Jeżeli którejś brakuje, zaznacz to wprost.

Użyj **challenge**, żeby sprawdzić założenia i źródła. Następnie poproś **synthesis** o krótką rekomendację, punkty sporne i warunek zmiany decyzji. Możesz pracować po polsku na każdym etapie.

## Check the package

Run `python3 tests/check.py` with Python 3.10+ to check the package layout and metadata. Add `--codex` to test local installation and skill discovery in a temporary profile. Neither check requests model answers. Use the [behaviour cases](tests/behaviour.md) for a separate review of generated answers.
