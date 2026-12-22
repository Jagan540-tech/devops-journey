output "vpc_id" {
  value = module.network.vpc_id
}

output "security_group_id" {
  value = module.network.security_group_id
}

output "instance_id" {
  value = module.compute.instance_id
}

output "public_ip" {
  value = module.compute.public_ip
}

output "app_url" {
  description = "Open this in a browser after ~2 minutes"
  value       = "http://${module.compute.public_ip}:${var.app_port}"
}
