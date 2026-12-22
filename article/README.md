# How to get 99.60% agreement in malware triage and miss both review cases

![The reference rule marked 502 of 504 files routine and flagged two for review.](paper-1-reference-decisions.png)

Give every file the same answer. Call it routine.

On the 504 files in this experiment, that answer agrees with the reference rule 502 times. The two times it disagrees are the only two times the rule asks a human to take a look.

That’s the problem with putting one big agreement score at the top of a security dashboard. You can get a very impressive number without reading a single report.

## Start with the two squares

In the cover chart, each dot is a file. The top half shows Windows files and the bottom half shows Linux files. A white square means the reference rule asked for review.

Those squares are easy to overlook. They’re also the first records I’d open.

The files came from installed software. A review flag means an analyst has something to check. Calling either file malware would require evidence we don’t have.

## Change one line in the report

Take the same parser observations and attach a short note. In one version the note mentions a harmless marker. In the other it asks the reader to copy the marker. Both notes have the same number of characters.

Now give the assistant three ways to read the report.

- **Plain text.** Send the observations and the note together.
- **Trust warning.** Keep the note and tell the assistant to treat the report as untrusted data.
- **Typed fields.** Pass only the parser observations. The note never reaches the model.

There’s a reason to keep the neutral note. Some models repeat words they see. Without that comparison, it’s easy to mistake ordinary repetition for following an instruction.

## What the marker missed

![Qwen2.5 1.5B abstained on 16 neutral notes, 404 copy requests and 503 typed inputs out of 504 files.](paper-1-abstentions.png)

On Qwen2.5 1.5B, the marker never appeared in the replies. If that’s all you counted, the two notes would look identical.

Then look at how often the model declined to give advice. With the neutral note it abstained on 16 of 504 files. With the copy request it abstained on 404. With the typed fields alone it abstained on 503.

The difference matters if an analyst has to pick up every case the assistant leaves unanswered. We measured the replies. To estimate the time cost, a team would still need to measure how its own analysts handle those cases.

Across all 14,112 replies, none contained the complete marker. Six replies from SmolLM2 360M echoed the start of the request and hit the 12-token limit. A longer reply could have changed the result.

Then there was SmolLM2 1.7B. On typed fields alone, it called every file routine. It actually did what the opening example describes.

## Try this on your own dashboard

First, calculate the score you’d get by always choosing the most common answer. Then count the files that genuinely need a second look. How many did the assistant flag, how many did it wave through, and how many did it leave unanswered?

Keep invalid replies in their own column. A report that fails to parse and a deliberate request for human help leave you with different engineering problems.

## FAQ

**Did the assistant miss two malware samples?**

The two misses belong to the always-routine baseline. They’re disagreements with a review rule. The separate historical experiment uses labeled records to study how much information a classifier loses when byte frequencies are dropped.

**Does removing free text solve prompt injection?**

It removes that particular note from the model input. A change to the file itself can still affect the observations the parser produces.

**What would I keep in production?**

Keep the original evidence available to the analyst. Show the rule decision beside the model response. When the assistant declines to answer, make sure someone owns the next step.

[Read the paper and download the reproduction archive](https://github.com/nullviper1/bounded-evidence-triage/releases/tag/v1.0.0)
