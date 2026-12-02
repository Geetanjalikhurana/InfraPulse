# Terraform does not talk to VirtualBox directly here. Instead it owns the
# *desired state* of the lab (the nodes variable), renders the files the other
# tools consume, and drives Vagrant to realise the VMs.

locals {
  by_role = {
    for role in ["web", "monitor"] :
    role => [for name, n in var.nodes : "${name} ansible_host=${n.ip}" if n.role == role]
  }
}

# Machine definitions read by vagrant/Vagrantfile
resource "local_file" "vagrant_nodes" {
  filename = "${path.module}/../vagrant/nodes.json"
  content  = jsonencode(var.nodes)
}

# Ansible inventory generated from the same source of truth
resource "local_file" "ansible_inventory" {
  filename = "${path.module}/../ansible/inventory/terraform_hosts.ini"
  content = templatefile("${path.module}/templates/inventory.tftpl", {
    webservers = local.by_role["web"]
    monitoring = local.by_role["monitor"]
  })
}

# Snapshot shown on the dashboard's Infrastructure page
resource "local_file" "infra_snapshot" {
  filename = "${path.module}/generated/infra.json"
  content  = jsonencode({ nodes = var.nodes })
}

resource "null_resource" "vagrant_lab" {
  count = var.provision_vms ? 1 : 0

  triggers = {
    nodes_hash  = sha1(jsonencode(var.nodes))
    vagrant_dir = abspath("${path.module}/../vagrant")
  }

  provisioner "local-exec" {
    working_dir = self.triggers.vagrant_dir
    command     = "vagrant up"
  }

  provisioner "local-exec" {
    when        = destroy
    working_dir = self.triggers.vagrant_dir
    command     = "vagrant destroy -f"
  }

  depends_on = [local_file.vagrant_nodes]
}
