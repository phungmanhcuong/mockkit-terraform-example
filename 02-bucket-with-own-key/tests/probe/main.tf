# Runs probe.py with some values, and gives back what it found.
terraform {
  required_providers {
    external = { source = "hashicorp/external" }
  }
}

variable "step" { type = string }
variable "with" { type = map(string) }

data "external" "probe" {
  program = ["python", "${path.module}/probe.py", var.step]
  query   = var.with
}

output "found" { value = data.external.probe.result }
