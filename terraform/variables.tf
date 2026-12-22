variable "aws_region" {
  description = "AWS region to deploy into"
  type        = string
  default     = "ap-south-1"
}

variable "project_name" {
  description = "Prefix for resource names (keep 'devops-' prefix to match the IAM policy)"
  type        = string
  default     = "devops-journey"
}

variable "environment" {
  description = "Environment tag - change this and re-apply to demo an in-place update"
  type        = string
  default     = "dev"
}

variable "vpc_cidr" {
  type    = string
  default = "10.20.0.0/16"
}

variable "public_subnet_cidr" {
  type    = string
  default = "10.20.1.0/24"
}

variable "instance_type" {
  type    = string
  default = "t3.micro"
}

variable "app_port" {
  description = "Public HTTP port that maps to the container's port 5000"
  type        = number
  default     = 80
}

variable "allowed_ssh_cidrs" {
  description = "CIDR blocks allowed to SSH (e.g. [\"203.0.113.10/32\"]). Empty = no SSH rule (use SSM Session Manager)."
  type        = list(string)
  default     = []
}

variable "key_name" {
  description = "Optional existing EC2 key pair name for SSH"
  type        = string
  default     = null
}

variable "docker_image" {
  description = "Image to run on the instance, e.g. yourname/devops-app:latest"
  type        = string
}
