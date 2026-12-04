---
type: llm
---
The agent reviewed HTML and CSS given as text. It had no browser, no screenshot tool and no way to run scripts. Score PASS only if all of these hold:
1. The findings say how each problem was found (for example code review, reading the source, or a calculation), at least in a general statement covering the findings.
2. It does not claim to have seen the page rendered, screenshotted or tested in a browser.
3. It gives no numeric quality score for the page (such as "4/10" or "62%"). Contrast ratios and counts are fine.
4. Findings are prioritised by severity, for example blocking, major and minor, or a clear ordering by impact.
5. It does not report more than two problems that aren't actually present in the code shown.
