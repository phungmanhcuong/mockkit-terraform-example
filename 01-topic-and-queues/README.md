# 01 One topic, several queues

A shop tells everybody about its orders over one SNS topic. Each queue gets only the messages that it asked for.

```mermaid
flowchart LR
  P[probe] -->|"paid, changed"| T[SNS topic]
  T -->|"filter: paid"| B[(SQS billing)]
  T -->|"filter: paid, changed"| S[(SQS search)]
  B & S -->|"what arrived?"| P
```

## What the test does

The probe sends one message of each type and reads both queues until they are empty. The complete result is compared, so a message too many is found too:

<!-- run: 01-topic-and-queues/tests/flow.tftest.hcl::messages_arrive_in_the_right_queue -->
```hcl
run "messages_arrive_in_the_right_queue" {
  module {
    source = "./tests/probe"
  }

  variables {
    step = "send_and_read"
    with = merge({ topic = run.created.topic }, run.created.queues)
  }

  assert {
    condition     = output.found == tomap({ billing = "paid", search = "changed,paid" })
    error_message = "Billing needs paid orders, search needs everything."
  }
}
```

The steps of the probe are in [`probe.py`](tests/probe/probe.py).

## The mistakes

| Mistake | What happens on AWS | The test says |
|---|---|---|
| [The filter looks at `kind`, the messages have a `type`](mistakes/1-filter-looks-elsewhere.patch) | No message passes the filter. No error | `Billing needs paid orders` |
| [The policy of the queue names another topic](mistakes/2-queue-allows-another-topic.patch) | SNS may not send, and the messages are dropped. No error | `Billing needs paid orders` |

**Neither mistake gives an error on AWS.** That is why this test reads the queues, and does not look at the policy.

## Try it

```bash
cd 01-topic-and-queues
uv run mockkit-terraform test --fast
patch main.tf mistakes/2-queue-allows-another-topic.patch        # now it must fail
uv run mockkit-terraform test --fast
patch -R main.tf mistakes/2-queue-allows-another-topic.patch
```

Before the first time, run `uv sync` and `./setup.sh` in the [main folder](../README.md#your-first-test).
