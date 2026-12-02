data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"] # Canonical

  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd/ubuntu-jammy-22.04-amd64-server-*"]
  }
}

data "aws_vpc" "default" {
  default = true
}

resource "aws_key_pair" "lab" {
  key_name   = "infrapulse-lab"
  public_key = file(pathexpand(var.public_key_path))
}

resource "aws_security_group" "lab" {
  name        = "infrapulse-lab"
  description = "InfraPulse lab: admin access from one IP, free traffic inside the group"
  vpc_id      = data.aws_vpc.default.id

  dynamic "ingress" {
    for_each = { ssh = 22, http = 80, dashboard = 5000 }
    content {
      description = "${ingress.key} from my IP"
      from_port   = ingress.value
      to_port     = ingress.value
      protocol    = "tcp"
      cidr_blocks = [var.my_ip_cidr]
    }
  }

  ingress {
    description = "All traffic between lab nodes (Nagios checks, SSH)"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    self        = true
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_instance" "node" {
  for_each = var.nodes

  ami                         = data.aws_ami.ubuntu.id
  instance_type               = each.value.instance_type
  key_name                    = aws_key_pair.lab.key_name
  vpc_security_group_ids      = [aws_security_group.lab.id]
  associate_public_ip_address = true

  metadata_options {
    http_tokens = "required"
  }

  root_block_device {
    volume_size = 20
    volume_type = "gp3"
    encrypted   = true
  }

  tags = {
    Name = "infrapulse-${each.key}"
    Role = each.value.role
  }
}

locals {
  by_role = {
    for role in ["web", "monitor"] :
    role => [
      for name, n in var.nodes :
      "${name} ansible_host=${aws_instance.node[name].public_ip} private_ip=${aws_instance.node[name].private_ip}"
      if n.role == role
    ]
  }
}

resource "local_file" "ansible_inventory" {
  filename = "${path.module}/../../ansible/inventory/aws_hosts.ini"
  content = templatefile("${path.module}/inventory.tftpl", {
    webservers       = local.by_role["web"]
    monitoring       = local.by_role["monitor"]
    private_key_path = var.private_key_path
  })
}

# Shown on the dashboard's Infrastructure page
resource "local_file" "infra_snapshot" {
  filename = "${path.module}/../generated/infra.json"
  content = jsonencode({
    nodes = {
      for name, n in var.nodes : name => {
        ip     = aws_instance.node[name].private_ip
        role   = n.role
        memory = null
        cpus   = null
      }
    }
  })
}
