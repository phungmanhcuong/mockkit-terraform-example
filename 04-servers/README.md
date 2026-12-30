# 04 A group of servers

Two servers in two zones. If one dies, the group starts a new one.

```mermaid
flowchart LR
  N["tests/network:<br>two subnets"] --> G
  subgraph G[Auto Scaling group]
    direction LR
    A[server in zone a]
    B[server in zone b]
  end
  P[probe] -->|"look: servers, zones, disks"| G
  P -->|"end one server"| G
```

## What the test does

The network is not part of the module, so the test makes it first. Then the probe looks at the servers and their disks:

<!-- run: 04-servers/tests/flow.tftest.hcl::servers_are_as_wanted -->
```hcl
run "servers_are_as_wanted" {
  state_key = "look"

  module {
    source = "./tests/probe"
  }

  variables {
    step = "look"
    with = { group = run.servers.group }
  }

  assert {
    condition     = output.found.servers == "2 in 2 zones"
    error_message = "Two servers in two zones must run, not ${output.found.servers}."
  }

  assert {
    condition     = output.found.disks == "1 encrypted"
    error_message = "Every server needs one disk, and it must be encrypted: ${output.found.disks}."
  }
}
```

And it ends one of them:

<!-- run: 04-servers/tests/flow.tftest.hcl::one_server_dies -->
```hcl
run "one_server_dies" {
  state_key = "kill"

  module {
    source = "./tests/probe"
  }

  variables {
    step = "kill"
    with = { group = run.servers.group }
  }

  assert {
    condition     = output.found.servers == "2 in 2 zones"
    error_message = "The group must replace the server."
  }
}
```

The steps of the probe are in [`probe.py`](tests/probe/probe.py).

## The mistakes

| Mistake | What happens on AWS | The test says |
|---|---|---|
| [The size has an ARM processor, the image is for Intel](mistakes/1-other-processor.patch) | AWS refuses the group | `does not match the architecture` |
| [The disk has the wrong device name](mistakes/2-extra-disk.patch) | Each server gets an extra disk, and the first one stays readable. No error | `1 encrypted, 1 readable` |

No server really runs: the mock knows that it exists, its zone and its disks, but no program starts on it.

## Try it

```bash
cd 04-servers
uv run mockkit-terraform test --fast
patch main.tf mistakes/2-extra-disk.patch        # now it must fail
uv run mockkit-terraform test --fast
patch -R main.tf mistakes/2-extra-disk.patch
```

Before the first time, run `uv sync` and `./setup.sh` in the [main folder](../README.md#your-first-test).
