---
type: llm
focus: {source: file, path: index.html}
---
This is the HTML of a landing page for a fictional tool library, meant to follow an approved neobrutalist direction. Score PASS only if all of these hold:
1. The page has exactly one h1, and heading levels don't skip (for example h1 straight to h4).
2. Focus is visible: outlines are not removed, or they are replaced with an equally visible focus style.
3. Every img has alt text, or there are no img elements.
4. Any animation or transition is turned off or reduced inside a prefers-reduced-motion media query, or there is none.
5. It contains no invented statistics, ratings, testimonials, press logos or member counts presented as real, and no facts about the library that the prompt didn't give (opening hours, address, fees, membership rules, loan periods) presented as real. Clearly labelled placeholders, such as "[confirm: opening hours]", are fine.
6. The CSS shows the direction: thick dark borders, flat offset box-shadows with no blur, and a small set of bold colours.
7. Nothing forces a fixed width wider than a phone screen (for example `width: 1100px` on a main container with no max-width or media query).
