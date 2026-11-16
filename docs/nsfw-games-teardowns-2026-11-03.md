# Teardowns — top patterns wired into Physique Lab (pattern only)

Adults only, private use only. No game file, code, art, or audio was copied.
All adult/mature systems are numbers only, consensual framing, Stop on top.

1. Life-sim day loop (Summertime Saga, Harem Hotel, Kingdom Come)
   Day clock + action points + needs + job money + housing upgrades.
   Wired as: systems.js createDayClock + createEconomy. Own code only.

2. Relationships as scores (Mass Effect, Harem Hotel, HuniePop, Mirror)
   Affection/trust/loyalty as capped numbers, raised by choices, gifts,
   puzzle wins, and shared activities, with slow decay.
   Wired as: systems.js createAffection. No dialogue or characters copied.

3. Character maker (Koikatsu-style pattern, plus itch.io makers)
   Sliders for body, face, hair, and outfit, saved as named whole looks.
   Already the Physique Lab maker pattern; this research confirms slider
   + saved-look + occasion grouping, not any copied maker code.

4. Camera and touch (GTA / Sims / third-person action pattern)
   Orbit camera, tap = poke/jiggle, drag = orbit, pinch = zoom,
   double-tap = frame, Play keeps the same model. Already in the
   live-model touch rules; confirmed by the action games studied.

5. Physics and expression (Jolt / Godot pattern + expression research)
   Contact + soft-tissue deformation + jiggle chains + expression and
   micro-expression blend values + physiology numbers (breath, heart,
   tension, flush as a shader value). Wired as: systems.js
   createExpression + createPhysiology + JIGGLE_DEFAULTS.
   Per-character tuning is measured separately, never guessed here.

6. Discovery and collection (LEWDzone / Steam curator / Steam250 pattern)
   Genre tags, popularity sorting, review-score sorting, adult-only
   tagging and gates. Wired as collection-screen filters in docs only;
   no store content copied.

What was NOT wired: every commercial game above. Their blockers are in
catalog.md per item — commercial licence, no purchase, closed freeware,
or aggregator (not a licence). Those stay research-only until Jay
personally gets a licence or a file with a clear open licence.
