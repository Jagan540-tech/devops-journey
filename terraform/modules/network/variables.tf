variable "project_name" { type = string }
variable "environment" { type = string }
variable "vpc_cidr" { type = string }
variable "public_subnet_cidr" { type = string }
variable "app_port" { type = number }
variable "allowed_ssh_cidrs" {
  type    = list(string)
  default = []
}
