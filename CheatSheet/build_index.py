#!/usr/bin/env python3
"""One-page keyword -> page index for past_exam_solutions_compact.pdf.
Page numbers are read from the PDF itself (first page in a year's range where the
question label appears), so rebuild the PDF first, then run this.
Render: node render_pdf.js solutions_index.html solutions_index.pdf"""
import html, os, re, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
PDF = os.path.join(here, "past_exam_solutions_compact.pdf")

pages = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", PDF], capture_output=True, text=True).stdout).group(1))
text = {p: subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), PDF, "-"], capture_output=True, text=True).stdout
        for p in range(1, pages + 1)}
starts = {}                                   # year -> first page
for p, t in text.items():
    m = re.search(r"^(20\d\d) · CS5730", t, re.M)
    if m: starts[m.group(1)] = p
years = sorted(starts)
rng = {y: range(starts[y], (starts[years[i + 1]] if i + 1 < len(years) else pages + 1)) for i, y in enumerate(years)}

def page(year, q):
    for p in rng[year]:
        if re.search(rf"^Q{re.escape(q)}\b", text[p], re.M):
            return p
    sys.exit(f"not found: {year} Q{q}")

# (topic, [(year, question), ...])   grouped by course area
SECTIONS = [
 ("Synchronization", [
  ("Disabling interrupts (user-level sync)", [("2011","1.1"),("2013","1.1"),("2021","4"),("2022","1")]),
  ("Busy waiting / spinlock", [("2013","1.2"),("2021","7.1"),("2022","6.1")]),
  ("Semaphore with block / wakeup", [("2021","7.2"),("2022","6.2")]),
  ("wait()/signal() not atomic", [("2011","1.3")]),
  ("TestAndSet, Swap (+ non-atomic fail)", [("2013","5.1"),("2013","5.2"),("2013","5.3"),("2013","5.4")]),
  ("Peterson proof / variant", [("2011","7"),("2011","8")]),
  ("Race condition (bank account)", [("2013","6")]),
  ("Bounded buffer: BUFFER_SIZE-1", [("2021","8"),("2022","7")]),
  ("Bounded buffer: empty / full semaphores", [("2013","1.3")]),
  ("Monitor: Hoare vs signal-and-continue", [("2019","5"),("2022","2")]),
  ("Monitor via semaphores (S&C code)", [("2022","3")]),
  ("Dining philosophers (monitor, S&C)", [("2019","6")]),
  ("Monitor queue contents (x.signal, y.wait)", [("2011","5.1"),("2011","5.2"),("2011","5.3")]),
 ]),
 ("CPU scheduling", [
  ("Multilevel queue: 2 inter-queue schemes", [("2011","3.1"),("2013","4.1"),("2019","7.1"),("2021","6.1"),("2022","5.1")]),
  ("Multilevel feedback queue (modify)", [("2013","4.3"),("2019","7.2"),("2021","6.2"),("2022","5.2")]),
  ("I/O-bound vs CPU-bound importance", [("2013","4.2")]),
  ("Linux inter-queue scheduling", [("2011","3.2")]),
  ("Scheduling criteria conflicts (5 pairs)", [("2011","6"),("2020","5"),("2021","5")]),
  ("CPU utilization vs throughput", [("2013","1.4")]),
  ("Regressive round-robin", [("2013","2"),("2019","3"),("2020","3")]),
  ("Lottery scheduling", [("2019","2"),("2020","2")]),
  ("Processor affinity", [("2019","1.3"),("2020","1.3"),("2021","3")]),
  ("RMS and EDF Gantt charts", [("2021","9.1"),("2021","9.2"),("2022","8.1"),("2022","8.2")]),
 ]),
 ("Processes and threads", [
  ("fork() count (processes / threads)", [("2013","7"),("2019","4"),("2020","4")]),
  ("exec() before fork()", [("2019","1.1"),("2020","1.1"),("2021","1")]),
  ("fork()/exec() in multithreaded process", [("2013","1.5"),("2019","1.2"),("2020","1.2")]),
  ("100 pthreads program (join, param)", [("2019","8"),("2020","6")]),
  ("Many-to-one on multiprocessor", [("2013","3")]),
  ("Many-to-many: kernel threads vs CPUs", [("2011","2.1"),("2011","2.2"),("2011","2.3")]),
  ("Multithreading does not help", [("2011","1.2")]),
  ("Socket port vs process id", [("2021","2")]),
 ]),
 ("Memory", [
  ("Logical / physical address bits", [("2011","4.1"),("2011","4.2")]),
  ("48-bit address, 4K pages, page table", [("2022","4")]),
  ("Intel 80386 translation (+ pros / cons)", [("2020","7.1"),("2020","7.2"),("2020","7.3")]),
  ("Demand paging, page-fault rate (EAT)", [("2020","8")]),
 ]),
]

def refs(lst):
    by = {}
    for y, q in lst:
        by.setdefault((y, page(y, q)), []).append(q)
    out = []
    for (y, p), qs in by.items():
        lab = qs[0] if len(qs) == 1 else f"{qs[0]}–{qs[-1]}"
        out.append(f"<span class='r'><b>p{p}</b> <i>'{y[2:]}&nbsp;Q{lab}</i></span>")
    return " ".join(out)

body = []
for title, rows in SECTIONS:
    body.append(f"<h2>{title}</h2><table>")
    for topic, lst in rows:
        body.append(f"<tr><td class='t'>{html.escape(topic)}</td><td>{refs(lst)}</td></tr>")
    body.append("</table>")

strip = " ".join(f"<span class='y'><b>{y}</b> p{rng[y][0]}–{rng[y][-1]}</span>" for y in years)
page_html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Solutions Index</title><style>
:root{{ --acc:#0b4f8a; --rule:#c8ccd2; --box:#f3f5f8; }}
@page{{ size: Letter; margin: 0.35in 0.4in; }}
*{{ box-sizing:border-box; }} html,body{{ background:#fff; color:#111; }}
body{{ font: 9.6pt/1.28 "Helvetica Neue", Arial, sans-serif; margin:0; padding:14px; max-width:8in; }}
@media print{{ body{{ padding:0; max-width:none; }} }}
h1{{ font-size:15pt; margin:0 0 2px; }} .sub{{ color:#444; font-size:8.8pt; margin-bottom:4px; }}
.years{{ margin:3px 0 4px; padding:3px 6px; background:var(--box); border:1px solid var(--rule); }}
.y{{ display:inline-block; margin-right:10px; white-space:nowrap; }}
.cols{{ column-count:2; column-gap:14px; column-rule:1px solid var(--rule); }}
h2{{ font-size:10.5pt; background:var(--acc); color:#fff; padding:1px 5px; margin:6px 0 2px; break-after:avoid; }}
h2:first-child{{ margin-top:0; }}
table{{ border-collapse:collapse; width:100%; margin-bottom:2px; }}
td{{ border-bottom:1px solid #e2e5e9; padding:2.5px 3px; vertical-align:top; }}
td.t{{ width:42%; font-weight:600; }}
.r{{ display:inline-block; white-space:nowrap; margin-right:5px; }} .r b{{ color:var(--acc); }} .r i{{ font-style:normal; color:#333; }}
.foot{{ margin-top:6px; font-size:8.4pt; color:#555; }}
</style></head><body>
<h1>Past Exam Solutions: Index</h1>
<div class="sub">For <b>past_exam_solutions_compact.pdf</b> ({pages} pages). Find the topic, then turn to the page (<b>p</b>) shown; <i>'22 Q4</i> means the 2022 paper, question 4. Where one topic repeats across years, every occurrence is listed, and the answers are identical, so any one will do.</div>
<div class="years"><b>Pages of each paper:</b> {strip}</div>
<div class="cols">{''.join(body)}</div>
<div class="foot">Page = where the question starts; a long answer (code, diagrams) may continue on the next page. Other pages: cheat sheet = <b>os_midterm_cheatsheet_compact.pdf</b>.</div>
</body></html>"""
open(os.path.join(here, "solutions_index.html"), "w").write(page_html)
print("wrote solutions_index.html")
