output "public_ips" {
  description = "Public IP of every node (these change if an instance is stopped and started)"
  value       = { for name, i in aws_instance.node : name => i.public_ip }
}

output "dashboard_url" {
  value = "http://${one([for name, n in var.nodes : aws_instance.node[name].public_ip if n.role == "monitor"])}:5000"
}

output "nagios_url" {
  value = "http://${one([for name, n in var.nodes : aws_instance.node[name].public_ip if n.role == "monitor"])}/nagios4/"
}
