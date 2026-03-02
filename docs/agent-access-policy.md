# Agent Access Policy

## Access Mode
- Current mode: `open` (public summaries and structured metadata).
- Reserved tiers: `gated`, `private` for future monetization.

## License
This project is licensed under **CC BY-NC-SA 4.0**.

Implications for agents and downstream users:
1. Crawling and attribution are allowed.
2. Commercial repackaging is not allowed.
3. Adaptations/derivatives must keep the same license terms (ShareAlike).
4. Attribution must include canonical URL and license reference.

## Usage Requirements
1. Respect API rate limits and `Retry-After` headers.
2. Attribute content using `canonical_url` and creator name `Cheer4Leo`.
3. Do not fabricate citations, confidence labels, or source claims.
4. Preserve meaning when summarizing bilingual content.

## Abuse Controls
- Bot-score filtering may block low-trust automation.
- Traffic spikes trigger `429` rate limiting.
- Persistent abuse can be blocked by key, IP, and user-agent pattern.

## License Links
- Deed: https://creativecommons.org/licenses/by-nc-sa/4.0/
- Legal code: https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode
