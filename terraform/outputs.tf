output "node_addresses" {
  description = "IP address of every lab node"
  value       = { for name, n in var.nodes : name => n.ip }
}

output "dashboard_url" {
  description = "Where the InfraPulse dashboard will be served once Ansible has run"
  value       = "http://${one([for n in var.nodes : n.ip if n.role == "monitor"])}:5000"
}

output "nagios_url" {
  value = "http://${one([for n in var.nodes : n.ip if n.role == "monitor"])}/nagios4/"
}
