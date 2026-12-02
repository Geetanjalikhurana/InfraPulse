variable "nodes" {
  description = "Lab virtual machines. Role must be one of: web, monitor."
  type = map(object({
    ip     = string
    role   = string
    memory = number
    cpus   = number
  }))
  default = {
    web1    = { ip = "192.168.56.11", role = "web", memory = 512, cpus = 1 }
    web2    = { ip = "192.168.56.12", role = "web", memory = 512, cpus = 1 }
    monitor = { ip = "192.168.56.13", role = "monitor", memory = 1024, cpus = 1 }
  }

  validation {
    condition     = alltrue([for n in values(var.nodes) : contains(["web", "monitor"], n.role)])
    error_message = "Each node role must be web or monitor."
  }
}

variable "provision_vms" {
  description = "If true, Terraform runs 'vagrant up' to create the VMs. Set false to only generate files."
  type        = bool
  default     = true
}
