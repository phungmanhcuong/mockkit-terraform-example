# A group of servers in two zones. A server that dies is replaced.
terraform {
  required_version = ">= 1.11"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

variable "name" { type = string }
variable "subnets" { type = list(string) }

variable "size" {
  description = "Size of a server. Its processor must fit the image"
  type        = string
  default     = "t3.micro"
}

data "aws_ami" "linux" {
  most_recent = true
  owners      = ["amazon"]

  filter {
    name   = "name"
    values = ["al2023-ami-2023.*-x86_64"]
  }
}

resource "aws_launch_template" "server" {
  name                   = var.name
  image_id               = data.aws_ami.linux.id
  instance_type          = var.size
  update_default_version = true

  metadata_options {
    http_tokens = "required"
  }

  block_device_mappings {
    device_name = data.aws_ami.linux.root_device_name
    ebs {
      volume_type = "gp3"
      volume_size = 20
      encrypted   = true
    }
  }
}

resource "aws_autoscaling_group" "server" {
  name                = var.name
  min_size            = 2
  max_size            = 4
  vpc_zone_identifier = var.subnets

  launch_template {
    id      = aws_launch_template.server.id
    version = aws_launch_template.server.latest_version
  }
}

output "group" { value = aws_autoscaling_group.server.name }
