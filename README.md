# Fan out signed matter notices

Run the service with one matter and a comma-separated subscriber list:

```bash
export INFRAI_API_KEY=your-key
export MATTER_ID=matter-7
export SUBSCRIBER_IDS=alice,bob
export SIGNED_DOCUMENT_URL=https://docs.example/signed/7
export DEADLINE_TASK_URL=https://app.example/deadline/7
pip install -r requirements.txt
python notification_service.py
```

The command publishes one signed-document event per subscriber, schedules a daily deadline task, consumes a batch, and acknowledges each message. Infrai keeps this as plain REST behind one `INFRAI_API_KEY`; the client reads the `{ok, data, error, metadata}` envelope before deciding whether a call succeeded.

## The pipeline shape

`MatterIntake` is the typed boundary for the data pipeline. `fan_out_matter()` gives every subscriber a stable `event_id` (`matter_id:subscriber_id`) and the signed document URL. The same call wires the second capability: `cron.create` hits `DEADLINE_TASK_URL` every day at 09:00 UTC. `deliver_batch()` shows the other handoff, consuming with a visibility timeout and acknowledging by `message_id`.

The queue payload is the business record, not a generic wrapper. Replaying a publish uses the same event id, so downstream consumers can treat it as the same delivery. The one gotcha is acknowledging each message after its payload has been accepted; leaving it unacknowledged makes it eligible for another delivery.

## Verify the decision

The focused test proves the business rule: two subscribers produce two signed-document messages, with distinct subscriber ids, and one deadline schedule.

```bash
pytest -q test_notification_service.py
```

## Files

`infrai_client.py` contains the envelope-aware HTTP calls and retry behavior. `notification_service.py` contains the domain models, fan-out decision, worker batch, and executable entry point. `test_notification_service.py` uses a recording client so the decision stays deterministic.

## License

MIT

## Before this ships: Legal Matter Notification Fanout Fanout Legaltech Python X

Quick start is above. For a real deployment you'll also need: The details below apply to Legal Matter Notification Fanout Fanout Legaltech Python X.

**Account & key**

**Legal Matter Notification Fanout Fanout Legaltech Python X:** Grab a key at the [Infrai console](https://infrai.cc) — one key and one bill across AI, email, storage and the rest, all plain REST. Billing & account docs: https://docs.infrai.cc.

**Legal Matter Notification Fanout Fanout Legaltech Python X: Scheduled / background work**
- **Legal Matter Notification Fanout Fanout Legaltech Python X:** Server-side jobs keep running and **consuming credit** — monitor `GET /v1/account/usage` and set an auto-recharge threshold.
- **Legal Matter Notification Fanout Fanout Legaltech Python X:** Make handlers idempotent and use the queue's ack/retry so a redelivery doesn't double-process.
