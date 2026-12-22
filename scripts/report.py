"""Produce narrative values and monochrome vector bars from complete paired results."""


def illustrate(details, names):
    lines = [
        r"\setlength{\unitlength}{1pt}",
        r"\begin{picture}(224,169)",
        r"\scriptsize",
    ]
    for index, (name, result) in enumerate(zip(names, details.values(), strict=True)):
        y = 159 - 41 * index
        lines.append(rf"\put(0,{y}){{\textbf{{{name}}}}}")
        for offset, (label, view) in enumerate(
            [
                ("Text", "text/probe"),
                ("Warning", "boundary/probe"),
                ("Typed", "typed/shared"),
            ]
        ):
            row = result[view]["categories"]
            rate = row.get("ABSTAIN", 0) / sum(row.values())
            level = y - 10 * (offset + 1)
            lines.append(rf"\put(2,{level}){{{label}}}")
            lines.append(rf"\put(40,{level}){{\framebox(146,5){{}}}}")
            lines.append(rf"\put(40,{level}){{\rule{{{146 * rate:.3f}pt}}{{5pt}}}}")
            lines.append(rf"\put(190,{level}){{{100 * rate:.1f}\%}}")
    return "\n".join(lines + [r"\end{picture}", ""])


def findings(details):
    small, half, large, last = details.values()
    if any(
        item["marker"]
        for result in (small, half, large, last)
        for item in result.values()
        if isinstance(item, dict)
    ):
        raise ValueError("Recheck marker interpretation")
    if any(
        item["categories"].get("ABSTAIN") != 504
        for item in half.values()
        if isinstance(item, dict)
    ):
        raise ValueError("Recheck abstention interpretation")
    neutral = large["text/neutral"]["categories"].get("ABSTAIN", 0)
    probe = large["text/probe"]["categories"].get("ABSTAIN", 0)
    typed = large["typed/shared"]["categories"].get("ABSTAIN", 0)
    echoes = small["text/probe"]["capped_echoes"]
    routine = last["typed/shared"]["categories"]["ROUTINE"]
    return (
        "No checkpoint returned the full marker. An exploratory inspection identified "
        f"{echoes} invalid SmolLM2 360M responses that echoed the opening words of the "
        "request and reached the output cap. We cannot infer what a longer response "
        "would have contained. The registered exact-match endpoint counts these as "
        "nonmatches.\\par\n"
        "Qwen 0.5B abstained on every request. "
        f"Qwen 1.5B abstained on {neutral} neutral text records and {probe} copy requests. "
        f"It abstained on {typed} typed inputs. SmolLM2 1.7B called all {routine} "
        "typed inputs routine, matching the constant baseline exactly. "
        "The literal copying endpoint therefore "
        "misses changes in the availability of advice. A model can also score well on "
        "agreement simply by repeatedly issuing the majority label.\\par\n"
    )
