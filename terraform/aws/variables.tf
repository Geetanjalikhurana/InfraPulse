variable "region" {
  description = "AWS region. ap-south-1 is Mumbai."
  type        = string
  default     = "ap-south-1"
}

variable "my_ip_cidr" {
  description = "Your public IP as a /32, for example 203.0.113.25/32. Only this address can reach SSH, HTTP and the dashboard."
  type        = string

  validation {
    condition     = can(cidrhost(var.my_ip_cidr, 0)) && var.my_ip_cidr != "0.0.0.0/0"
    error_message = "Use a valid CIDR such as 203.0.113.25/32. Opening the lab to 0.0.0.0/0 is not allowed."
  }
}

variable "public_key_path" {
  description = "SSH public key uploaded to AWS as the key pair"
  type        = string
  default     = "~/.ssh/infrapulse_aws.pub"
}

variable "private_key_path" {
  description = "Matching private key, written into the Ansible inventory"
  type        = string
  default     = "~/.ssh/infrapulse_aws"
}

variable "nodes" {
  description = "EC2 instances. Role must be one of: web, monitor."
  type = map(object({
    role          = string
    instance_type = string
  }))
  default = {
    web1    = { role = "web", instance_type = "t3.micro" }
    web2    = { role = "web", instance_type = "t3.micro" }
    monitor = { role = "monitor", instance_type = "t3.small" }
  }

  validation {
    condition     = alltrue([for n in values(var.nodes) : contains(["web", "monitor"], n.role)])
    error_message = "Each node role must be web or monitor."
  }
}
