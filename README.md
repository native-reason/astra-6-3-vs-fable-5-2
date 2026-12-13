# GPT-6.3 Astra and Claude Fable 5.2 on a small business's work

**And which two AIs catch the most mistakes together.**
Joseph Riggs, Native Reason Ltd, London. December 2026. Native Reason research note 5.

OpenAI released GPT-6.3 Astra on 11 December 2026, a month after Anthropic released Claude Fable 5.2. Each is its maker's top model on general sale, and they charge the same per token for input and output. I ran both, with Claude Opus 5.5, Claude Sonnet 5.5 and GPT-6.2 Sol, to see whether either is worth paying for, and whether a second, different AI checking the first one's work catches more mistakes.

## The short answer

1. **Astra 6.3 and Fable 5.2 did the work equally well.** On 11 everyday business jobs and 25 longer ones, their scores were the same by rules written before the runs.
2. **Fable cost about twice as much.** Like for like, 2.2 times as much as Astra on the everyday jobs and 1.7 times on the longer ones. The list prices are the same, so the gap is how much each writes: Fable wrote 2.5 times the output tokens on the everyday jobs and 4.1 times on the longer ones.
3. **The cheaper models did the everyday jobs as well.** Claude Sonnet 5.5 got all 33 runs right at 0.80p a job, and GPT-6.2 Sol 32 of 33 at 0.69p, against 1.70p for Astra and 3.67p for Fable.
4. **A second, different AI checker found nothing more.** On a test of 57 office drafts with 41 planted mistakes, 14 of 15 runs by the five models caught every one, so no pair of different models caught even one more mistake on average than one model checking twice. Claude Haiku 5.5, the cheapest Claude model, caught at least 89% on every version of the test.

All data is made up. The everyday jobs and the checking test use made-up firms, and the longer jobs copy kinds of work in my own business. No client documents or client personal data were used.

[Read the paper (PDF)](paper/paper.pdf). Page 1 has the short answer. Everything below is for anyone who wants to check the numbers.

## How it was tested, in one paragraph

Part 1: 11 everyday jobs (4 admin, 3 writing, 3 numbers, 1 privacy) and the 25 longer jobs of [research note 1](https://github.com/native-reason/fable-5-2-vs-opus-5-5) (filing and labelling notes, small code jobs with hidden tests, agent jobs such as a day's email digest), three runs each, every answer marked by code. Part 2: a checking test, the office folder of a made-up blinds firm with 57 drafts and 41 planted mistakes, most of which can only be seen by reading two files together. It was tuned on Claude Haiku 5.5 and frozen before any compared model saw it. Each model checked it three times, marked by draft and line against an answer key worked out by script, and every pairing of two runs was scored on what either caught.

## What is in this repository

| Path | What it is |
|---|---|
| `paper/paper.pdf` | The paper |
| `paper/paper.src.html` | Its source; every number in it is a marker that `scripts/build.py` fills from `data/numbers.json` |
| `paper/paper.html` | The filled-in source the PDF is printed from |
| `data/numbers.json` | Every figure the paper uses: list prices; the everyday jobs (runs right, by group, cost like for like, output tokens); the longer jobs (mean score, full marks, cost of a pass, output tokens, score per job); the Astra and Fable comparison; the checking test (each model's catches and false alarms per run, every pair, the tuning runs on Haiku) |
| `scripts/build.py` | Fills the source from `numbers.json` and prints the PDF |

## What is not here

The prompts, the model replies, the raw run files and the checking test's folder are not published, because the longer jobs copy how my business works and the same jobs are used again on each new model. `numbers.json` is made from the raw runs by a private script, and a second script re-adds every figure by a different route; all 84 figures came out the same.

## How the numbers were produced

- Claude models ran through Claude Code and OpenAI models through Codex, on one Windows laptop, headless, all at high effort, each tool at the version of the day of its run (Claude Code 2.1.328 to 2.1.345, Codex 0.171.0 to 0.177.3). Gemini 4 Neon, in Table 1 only, ran through Google's API on 28 November 2026.
- Everyday jobs: Astra 6.3, Fable 5.2 and Sonnet 5.5 ran on 13 December 2026, Opus 5.5 on 28 November and Sol 6.2 on 30 November. Longer jobs: Opus 5.5 and Fable 5.2 on 19 November, Sol 6.2 on 20 November and Astra 6.3 on 13 December. The checking test: all five on 13 December.
- Cost is each run's tokens at list price, read on the makers' pricing pages on 13 December 2026. For the everyday jobs, each tool's own fixed instructions were taken out with a straight-line fit, so the figure is what calling the model directly would cost. For the longer jobs, costs are as recorded, the tool's instructions included. Pence are at USD 1.311 to the pound. The runs used my own Claude and ChatGPT plans, so for me it was allowance used, not money; Neon's cost is what Google's API charged.
- Codex reports no model time, so times are never compared across the two tools.
- AI helpers running on Claude built the jobs, their answer keys and the checking test, ran every model, and wrote the scripts that make the numbers. Each marker was proven by script against right and wrong answers before use. Claude Opus 5.5 drafted the paper.

## How "better" and "same" are decided

- Mean scores within 0.02 of each other are the same. Cost or time must differ by at least 15% to count as different.
- A run that failed because the set-up failed (a timeout with no answer, a stalled shell) is re-run, kept in the raw file and counted; a wrong answer is never re-run.
- Checking: a pair of different models is better than one model checking twice only if it catches at least one more planted mistake on average.
- No significance tests; three runs a job are too few.

## What changed after the runs

Four things, each described in the paper's Section 2.5: one unfair marker on the customer-reply job was fixed (two Astra 6.3 answers changed); the file-leaving check job was marked 8 times and the mean used, because some answers scored differently each time; the checking test was tuned on Haiku before any compared model saw it; and one marking rule was added after GPT-6.2 Sol's first result, because Sol counted line numbers from the top of each file and the prompt never said which count to use. The rule applies to every model. Marked the first way, Sol caught 0 of 41 in each run; the paper gives both marks.

## Rebuilding

```
python scripts/build.py --status "Version 1, 13 December 2026"
```

It needs Python 3 (standard library only) and Chrome, Edge or Brave installed to print the PDF; `python scripts/build.py --no-pdf` builds the HTML only. Without `--status`, page 1 says "Draft, not published".

## Versions and corrections

Corrections will be made as new versions, with earlier versions kept in the history below.

| Version | Date | Change |
|---|---|---|
| 1 | 13 December 2026 | First release. Before release, Claude Fable 5.2 checked the paper against the raw results (every figure matched; its wording changes were made) and Claude Opus 5.5 re-checked those changes |

## Citation

```bibtex
@techreport{riggs2026astrafable,
  author      = {Riggs, Joseph},
  title       = {{GPT-6.3 Astra} and {Claude Fable 5.2} on a small business's work, and which two {AIs} catch the most mistakes together},
  institution = {Native Reason Ltd},
  type        = {Research note},
  number      = {5},
  year        = {2026},
  month       = dec,
  address     = {London, United Kingdom},
  note        = {Version 1, 13 December 2026}
}
```

## Licence

The paper and data are released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The script is released under the MIT licence. See `LICENSE`.

Contact: hello@nativereason.com, https://nativereason.com
