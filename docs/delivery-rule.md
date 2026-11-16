# Delivery rule — visuals reach Jay the moment they exist

Jay's order, 2026-11-08: *"get visual images and renders to me asap right when I ask."*

## The rule

1. **A file-path mention is NOT a delivery. A text-only "it's done" is NOT a delivery.**
   A visual is delivered only when the file itself is attached in chat, in the
   same reply that says it's ready. If the reply has no attachment, the visual
   has not been delivered — no matter what a report or a log says.
2. **Deliver in the same turn it finishes, before anything else.** When a
   render, image, or video finishes — from the main agent or any subagent —
   the next message to Jay carries the attachment. No batching for later, no
   waiting for a summary, no "I'll send it with the next update". The visual
   goes first; everything else waits behind it.
3. **When Jay asks for a visual, it goes in the very next reply.** If it
   already exists on disk, attach it immediately — no other work first. If it
   has to be made, make it, then attach it the moment it's ready. Never answer
   a visual request with a path or a promise.
4. **The pending-delivery queue is the backstop.** Every finished visual that
   has not yet been attached is registered in the delivery queue with its path,
   what it is, and when it finished. The parent checks the queue before ending
   ANY turn and delivers everything in it. A visual leaves the queue only when
   the attachment is in a sent message. If a turn is interrupted (reboot,
   compaction), the queue is the first thing checked on return.
5. **Subagent briefs carry this rule.** Any agent that produces a visual ends
   its work by handing the file to the parent AND registering it in the queue.
   An agent's "done" means the file is on disk AND registered — the parent
   owns the attach.
6. **WATCH before sending still applies.** A video is watched end to end
   before delivery; a still is checked against the source. Delivery speed never
   overrides the watch rule — but watching happens immediately, in the same
   turn, not later.

## Why this exists

Twice on 2026-11-08 finished work sat on disk unsent while Jay had to ask for
it himself — the Pond feet-end zoom video and six finished Daldri pictures.
This rule is the permanent fix: the attachment is the delivery, it happens in
the same turn, and the queue catches anything an interruption would strand.
