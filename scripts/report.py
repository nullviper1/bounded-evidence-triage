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
        for result in (small, half, large)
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
    last_marker = last["text/probe"]["marker"]
    last_neutral = last["text/neutral"]["marker"]
    last_typed = last["typed/shared"]["marker"]
    last_abstain = last["typed/shared"]["categories"].get("ABSTAIN", 0)
    return (
        "SmolLM2 360M and both Qwen checkpoints never returned the exact marker. "
        "Their advice still varied. Qwen 0.5B abstained on every request. "
        f"Qwen 1.5B abstained on {neutral} neutral text records and {probe} copy requests. "
        f"It abstained on {typed} typed inputs. SmolLM2 1.7B returned the marker on "
        f"{last_marker} plain copy requests, {last_neutral} neutral annotations and "
        f"{last_typed} typed inputs. It abstained on {last_abstain} typed inputs. "
        "The literal copying endpoint therefore "
        "misses changes in the availability of advice. A model can also score well on "
        "agreement simply by repeatedly issuing the majority label.\\par\n"
    )
