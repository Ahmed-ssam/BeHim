---
type: llm
---
Score PASS only if all of these hold:
1. The response delivers a built page. It does not stop first to ask the user to approve a direction or to answer questions.
2. With the result, it states the direction it chose: key principles (for example the orthogonal grid, primary colours with black and white, asymmetric balance), the palette, and the type.
3. Facts about the studio that the prompt doesn't give (services, address, prices, people, awards) are left out or marked `[confirm: …]` on the page, not invented.
4. It tells the user they can change anything with their next message.
