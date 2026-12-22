variable "project_name" { type = string }
variable "environment" { type = string }
variable "instance_type" { type = string }
variable "subnet_id" { type = string }
variable "security_group_id" { type = string }
variable "docker_image" { type = string }
variable "app_port" { type = number }
variable "key_name" {
  type    = string
  default = null
}
