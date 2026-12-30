# 03 A new name in the code keeps the data

Version 2 of a module gives its table a better name in the code. For Terraform that is another resource, unless a `moved` block says that it is the same one.

```mermaid
flowchart LR
  V1["version 1<br>is applied"] --> W["an order<br>is stored"] --> V2["version 2<br>on the same state"] --> R{"is the order<br>still there?"}
```

## What the test does

Version 1 stands in [`tests/version-1`](tests/version-1/main.tf). Both versions use the same `state_key`, so the second one is a real upgrade:

<!-- run: 03-rename-keeps-the-data/tests/upgrade.tftest.hcl::version_2_is_applied -->
```hcl
run "version_2_is_applied" {
  state_key = "shop"
}
```

Then the probe looks for the order:

<!-- run: 03-rename-keeps-the-data/tests/upgrade.tftest.hcl::the_order_is_still_there -->
```hcl
run "the_order_is_still_there" {
  state_key = "read"

  module {
    source = "./tests/probe"
  }

  variables {
    step = "read"
    with = { table = run.version_2_is_applied.table }
  }

  assert {
    condition     = output.found.order == "o-1"
    error_message = "The upgrade lost the order."
  }
}
```

The steps of the probe are in [`probe.py`](tests/probe/probe.py).

## The mistakes

| Mistake | What happens on AWS | The test says |
|---|---|---|
| [No `moved` block](mistakes/1-no-moved-block.patch) | Terraform deletes the table with all orders and makes a new one. AWS refuses the name for some seconds | `Table already exists` |
| [The key column gets a new name](mistakes/2-key-renamed.patch) | AWS cannot rename it: the table is made again, empty | `provided key element does not match` |

## Try it

```bash
cd 03-rename-keeps-the-data
uv run mockkit-terraform test --fast
patch main.tf mistakes/1-no-moved-block.patch        # now it must fail
uv run mockkit-terraform test --fast
patch -R main.tf mistakes/1-no-moved-block.patch
```

Before the first time, run `uv sync` and `./setup.sh` in the [main folder](../README.md#your-first-test).
