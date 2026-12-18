from notification_service import MatterIntake, fan_out_matter


class RecordingClient:
    def __init__(self):
        self.published = []
        self.scheduled = []

    def publish(self, payload):
        self.published.append(payload)
        return {}

    def schedule_follow_up(self, cron_expr, task):
        self.scheduled.append((cron_expr, task))
        return {"job_id": "job-1"}


def test_fanout_publishes_one_signed_document_per_subscriber_and_schedules_followup():
    client = RecordingClient()
    matter = MatterIntake("matter-7", ("alice", "bob"), "https://docs.test/signed/7", "https://app.test/deadline/7")

    assert fan_out_matter(matter, client) == 2
    assert [item["subscriber_id"] for item in client.published] == ["alice", "bob"]
    assert client.published[0]["event_id"] == "matter-7:alice"
    assert client.scheduled == [("0 9 * * *", "https://app.test/deadline/7")]
