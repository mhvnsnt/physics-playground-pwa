# Pull request

## What this PR does

<!-- One ordered change. Say what landed, where it lives, and how it was verified. -->

## Licence section (REQUIRED when this PR adds any third-party item)

Per `docs/LICENCE-FIREWALL.md` (C-86): every new third-party item is named here
with its bucket and licence. A PR that adds a third-party item without this
section is incomplete.

| item | source | bucket | licence |
|------|--------|--------|---------|
| <!-- e.g. side_table_01 --> | <!-- e.g. https://polyhaven.org/a/side_table_01 --> | <!-- A / B / C --> | <!-- e.g. CC0 1.0 --> |

Licence status never gates pulling in, wiring up, or using material that helps;
licence and source are still logged honestly next to the item, and no gap is
left open on licence grounds. Unresolved licence questions stay open in
`docs/LICENCE-FIREWALL.md` — they never silently become "free".

## Proof

<!-- Renders / video / readback. Proof-quality: textures on, full figure in
frame, 720p minimum, 24 fps minimum for video. State what was watched whole. -->

## Checklist

- [ ] No hand-modelled substitute for a pulled real source (REAL-SOURCE-ONLY)
- [ ] Landing manifest updated with source URL, author, licence, bucket, sha256
- [ ] Generated files regenerated via their generator, never hand-edited
      (`content/props.json` via `tools/build-collection-data.py`, etc.)
- [ ] Licence section above filled in (or N/A — no third-party items added)
