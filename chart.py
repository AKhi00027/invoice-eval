"""Render checks in the same order as the report, grouped by invoice type."""

from html import escape

COLOURS = {"correct": "#63DBBB", "wrong_amount": "#F59E87",
           "abstained": "#BDA7FA", "invalid": "#7890A5"}


def chart(reports):
    groups = {}
    for i, row in enumerate(next(iter(reports.values()))["rows"]):
        groups.setdefault(row["slice"], []).append(i)
    width = 322 + 25 * sum(map(len, groups.values())) + 15 * len(groups)
    height = 158 + 50 * len(reports)
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        '<title id="title">Invoice extraction by test case</title>',
        '<desc id="desc">One square per case, grouped by type. The report contains the raw answers.</desc>',
        '<rect width="100%" height="100%" rx="18" fill="#0D2133"/>',
        '<g font-family="Arial,Helvetica,sans-serif" fill="#F1F6FD">',
        '<text x="30" y="43" font-size="26" font-weight="bold">Which amounts were correct?</text>',
    ]
    for i, (name, report) in enumerate(reports.items()):
        y = 115 + i * 50
        svg.append(f'<text x="30" y="{y+7}" font-size="21">{escape(name)}</text>')
        x = 221
        for group, indices in groups.items():
            if i == 0:
                svg.append(f'<text x="{x}" y="80" fill="#A9C4D7" font-size="15" '
                           f'letter-spacing="1">{escape(group.upper())}</text>')
            for idx in indices:
                outcome = report["rows"][idx]["outcome"]
                svg.append(f'<rect x="{x}" y="{y-11}" width="20" height="22" '
                           f'rx="4" fill="{COLOURS[outcome]}"/>')
                x += 25
            x += 15
        svg.append(f'<text x="{width-26}" y="{y+7}" font-size="22" text-anchor="end">'
                   f'{report["correct"]}/{report["total"]}</text>')
    x = 31
    labels = {"correct": "Correct", "wrong_amount": "Wrong amount",
              "invalid": "Invalid output", "abstained": "Unneeded UNKNOWN"}
    for outcome, label in labels.items():
        if not any(r[outcome] for r in reports.values()):
            continue
        svg.append(f'<rect x="{x}" y="{height-39}" width="15" height="15" rx="3" '
                   f'fill="{COLOURS[outcome]}"/>')
        svg.append(f'<text x="{x+24}" y="{height-26}" font-size="17">{label}</text>')
        x += len(label) * 10 + 63
    svg.append("</g></svg>")
    return "\n".join(svg) + "\n"
