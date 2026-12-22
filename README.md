# The DevOps Journey: From Code to Cloud

One small Flask application, taken through the full DevOps lifecycle:
**Git -> Docker -> Jenkins -> GitHub Actions -> Terraform -> Prometheus + Grafana.**

| Endpoint   | Purpose                                              |
|------------|------------------------------------------------------|
| `/`        | Welcome message                                      |
| `/health`  | `{"status": "UP"}`                                   |
| `/version` | App version + uptime                                 |
| `/visits`  | Redis-backed counter (proves networking + volumes)   |
| `/metrics` | Prometheus metrics                                   |

## Repository layout

```
devops-journey/
├── main.py                     # Flask app
├── tests/test_app.py           # pytest unit tests (6 tests, no Redis needed)
├── requirements.txt            # all dependencies (incl. pytest)
├── pytest.ini
├── Dockerfile                  # multi-stage (builder -> runtime), non-root
├── .dockerignore  .gitignore  .env.example
├── Jenkinsfile                 # Phase 3 declarative pipeline
├── .github/workflows/ci-cd.yml # Phase 4 matrix tests + Docker Hub/GHCR publish
├── terraform/                  # Phase 5 (AWS) - modules/network, modules/compute, bootstrap/
├── terraform-local-docker/     # Phase 5 alternative, no cloud account needed
├── iam/                        # IAM policies for the Terraform user
├── monitoring/                 # Phase 6 Prometheus, Alertmanager, Grafana, node_exporter, cAdvisor
├── scripts/                    # install_docker.sh, install_jenkins.sh, git_conflict_demo.sh, stress.sh
└── docs/DevOps_Lab_Execution_Guide.pdf   # step-by-step execution guide
```

## Quick start (local)

```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
pytest -v
python main.py            # http://localhost:5000
```

## Docker (Phase 2)

```bash
docker build -t YOUR_DOCKERHUB_USERNAME/devops-app:1.0 .
docker network create app-net
docker volume create redis-data
docker run -d --name redis --network app-net -v redis-data:/data redis:7-alpine redis-server --appendonly yes
cp .env.example .env
docker run -d --name devops-app --network app-net --env-file .env -p 5000:5000 YOUR_DOCKERHUB_USERNAME/devops-app:1.0
curl localhost:5000/visits
docker exec devops-app python -c "import socket;print(socket.gethostbyname('redis'))"
```

## Things you MUST change

| Where | What |
|-------|------|
| Docker commands, Terraform `docker_image` | `YOUR_DOCKERHUB_USERNAME` -> your Docker Hub user |
| GitHub repo -> Settings -> Secrets -> Actions | `DOCKER_USERNAME`, `DOCKER_PASSWORD` (use a Docker Hub **access token**) |
| Jenkins -> Credentials | ID `dockerhub-creds` (Username with password; password = access token) |
| `monitoring/` | `GRAFANA_ADMIN_PASSWORD` env var (default is only for lab use) |
| `terraform/terraform.tfvars` | copy from `.example`, set image, region, optional SSH CIDR |

## CI/CD overview

* **GitHub Actions** (`ci-cd.yml`): tests on Python 3.10 and 3.12 in parallel. Only a push to `main` publishes to Docker Hub and GHCR, tagged with `${{ github.sha }}` and `latest`.
* **Jenkins** (`Jenkinsfile`): Checkout -> Test (venv + pytest) -> Build & Push. Triggered by a GitHub webhook (`http://<ngrok-url>/github-webhook/`).

## Terraform (AWS)

```bash
export AWS_PROFILE=devops-lab          # or AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY - never in code
cd terraform
cp terraform.tfvars.example terraform.tfvars   # edit docker_image
terraform init
terraform plan
terraform apply
terraform state list
# edit environment or instance_type in variables / tfvars, then:
terraform apply
terraform destroy
```

Optional remote state: `cd terraform/bootstrap && terraform init && terraform apply`, then rename
`terraform/backend.tf.example` to `backend.tf`, paste the bucket name, and run `terraform init -migrate-state`.

IAM: attach `iam/terraform-deployer-policy.json` to the IAM user/role that runs Terraform
(and `iam/terraform-bootstrap-policy.json` for the bootstrap step). The policy is scoped to resources
prefixed `devops-` and to region `ap-south-1` - edit both if you change the region or `project_name`.

No AWS account? Use `terraform-local-docker/` (Docker provider: network + container + module).

## Monitoring (Phase 6)

```bash
cd monitoring
docker compose up -d --build
```

| Service      | URL                    |
|--------------|------------------------|
| Prometheus   | http://localhost:9090  |
| Alertmanager | http://localhost:9093  |
| Grafana      | http://localhost:3000 (admin / `GRAFANA_ADMIN_PASSWORD`) |
| cAdvisor     | http://localhost:8080  |

Trigger the alert: `./scripts/stress.sh`, then watch **Alerts** in Prometheus go PENDING -> FIRING.
Grafana auto-loads the "DevOps Lab Overview" dashboard (CPU, memory, container count, uptime, request rate).

## Notes

* Cost: the AWS stack is one `t3.micro` - run `terraform destroy` when finished.
* Never commit `.env`, `*.tfvars`, `*.tfstate`, `.pem` keys (already in `.gitignore`).
* The assignment requires your **own** command logs, screenshots, and two real troubleshooting cases. This
  repo gives you the code; the evidence has to come from your own runs.

CI/CD pipeline configured with Jenkins and GitHub webhook.
