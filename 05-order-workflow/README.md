# 05 A workflow for orders

An order takes a piece from the stock. If nothing is left, it is refused. The workflow is Step Functions, with no Lambda function in between.

```mermaid
flowchart LR
  O([order]) --> T{{"TakeOne:<br>amount - 1, if amount >= 1"}}
  T -->|done| D([Done])
  T -.->|"condition failed"| S([SoldOut])
  T <--> B[(DynamoDB stock)]
```

## What the test does

One lamp is in stock, and two people order it:

<!-- run: 05-order-workflow/tests/flow.tftest.hcl::two_orders_for_the_last_lamp -->
```hcl
run "two_orders_for_the_last_lamp" {
  module {
    source = "./tests/probe"
  }

  variables {
    step = "order_twice"
    with = { workflow = run.created.workflow, stock = run.created.stock }
  }

  assert {
    condition     = output.found.first == "SUCCEEDED"
    error_message = "The first order must work: ${output.found.first}"
  }

  assert {
    condition     = output.found.second == "FAILED SoldOut"
    error_message = "The second order must be refused as sold out: ${output.found.second}"
  }

  assert {
    condition     = output.found.left == "0"
    error_message = "Nothing may be left, and never less than nothing: ${output.found.left}"
  }
}
```

The steps of the probe are in [`probe.py`](tests/probe/probe.py).

## The mistakes

| Mistake | What happens on AWS | The test says |
|---|---|---|
| [The workflow waits for an error that does not exist](mistakes/1-error-name-misspelled.patch) | The second order fails with a technical error, and nobody hears "sold out" | `must be refused as sold out` |
| [The role of the workflow may read the stock, not change it](mistakes/2-role-may-only-read.patch) | Every order fails | `AccessDeniedException` |

## Try it

```bash
cd 05-order-workflow
uv run mockkit-terraform test --fast
patch main.tf mistakes/1-error-name-misspelled.patch        # now it must fail
uv run mockkit-terraform test --fast
patch -R main.tf mistakes/1-error-name-misspelled.patch
```

Before the first time, run `uv sync` and `./setup.sh` in the [main folder](../README.md#your-first-test).
