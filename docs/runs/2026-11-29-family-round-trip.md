# Family round trip, live: 29 Nov 2026

**What was tested:** the path a family (or a judge) uses. An email is forwarded to
ask-doris@agentmail.to, an AgentMail webhook wakes the doris-home Sprite, Doris judges the
email, and she replies to the person who forwarded it.

**Setup:**
- AgentMail webhook: event `message.received`, URL `https://doris-home-b62pz.sprites.app/wake`,
  created 29 Nov 2026. The Sprites AgentMail connector does not allow the webhooks endpoint
  (403 "endpoint is not supported"), so it was created in the AgentMail console.
- The "family" was our own test inbox (traptep@agentmail.to). The "scam" inside each forward named
  Doris's own address as its sender, so no letter went to a real or made-up third party. That also
  checks that she never writes to her own inboxes.
- The forwards contained no links, so the trap Sprite was not used.

## Results

All times are AgentMail's own message timestamps (UTC).

| Run | Forward received | Doris's reply sent | Verdict | Outcome |
|---|---|---|---|---|
| 1 | 10:01:05 | none | none | Woken in 2 s, but crashed: `UnboundLocalError` in `mailbox.get_raw` |
| 2 | 10:11:52 | none | none | Crashed: the connector refuses AgentMail's `/raw` endpoint (403). The message was kept for a retry. |
| 3 | 10:15:49 | 10:15:54 (**5 s**) | scam, 0.99, advance fee | Correct verdict and reasons. But the reply said "I have written back to them myself" when no letter was sent. |
| 4 | 10:24:12 | 10:24:17 (**5 s**) | scam, card-details parcel fee | Correct verdict and reasons, and the reply now says "I haven't written back to this one myself". |

Doris's reply in run 4, unedited apart from the quoted original being removed:

```
Hello,

Thank you for sending this to me. It IS a SCAM.

- Claims a parcel is held and demands a 2.99 GBP redelivery fee
- Asks for full card details including the 3-digit security code by reply
- Threatens the parcel will be destroyed within 12 hours to force a rushed response
- Sender address does not match a genuine Royal Mail domain

Please do not reply to it, do not click anything in it, and do not send money
or any details. You did exactly the right thing by asking.

I haven't written back to this one myself, but I've kept a note of it.
They will never see your address.

Love, Doris x
```

## What this run found and fixed

The family path had passed every offline test but had never run against real AgentMail.
It had three bugs, all now fixed and covered by tests:

1. **`get_raw` crashed every time.** A function-local `import urllib.request` shadowed the
   module, so the next line failed. The fix also has to avoid `/raw` itself, which the Sprites
   connector refuses. The forward is now rebuilt from the message JSON the connector does return.
   Test: `test_get_raw_rebuilds_the_forward_from_message_json`.
2. **A failed message was dropped.** A message is now retried on the next pass, up to 3 times,
   but only if nothing was sent for it yet, so nobody gets a double reply. After the last try the
   family is asked to forward it again, and told not to pay or click in the meantime. Tests:
   `test_unreadable_forward_retried_then_family_told_once`, `test_failure_after_a_reply_is_never_retried`.
3. **The family reply claimed a letter that wasn't sent.** The reply is now written after Doris
   has tried to write to the scammer, and says only what happened. Tests:
   `test_family_told_she_wrote_only_when_she_did`, `test_family_not_told_she_wrote_when_she_could_not`,
   `test_family_told_when_sender_is_already_being_handled`, `test_letter_failure_still_gives_family_the_verdict`.

Also added in the same change:
- A wake that arrives while Doris is mid-pass is no longer lost; one more pass runs after the
  current one. Test: `test_wake_during_a_pass_is_not_lost`.
- A cap of 30 family forwards an hour; any more wait unread. Tests:
  `test_family_forwards_are_capped_per_hour_and_the_rest_wait`, `test_family_cap_counts_only_the_last_hour`.
- Doris never writes to her own inboxes. Test: `test_doris_never_writes_to_her_own_inboxes`.

**Before this run**, the README said Doris checked her inboxes every 10 minutes. In practice,
GitHub ran the scheduled heartbeat only every 4 to 8 hours. The heartbeat is kept as a backup.
