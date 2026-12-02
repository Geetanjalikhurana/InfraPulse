# InfraPulse

**Infrastructure Automation & Monitoring Dashboard**

InfraPulse is a DevOps lab project that brings infrastructure provisioning, configuration management, application deployment, and monitoring together in one workflow. It provides a web dashboard backed by a Python API, uses Nagios as the monitoring source, and supports two infrastructure paths: a local multi-VM lab with Vagrant and VirtualBox, or an AWS deployment managed with Terraform.

> **Project status:** This repository contains the project implementation and automation files. Cloud provisioning and monitoring require the relevant credentials, infrastructure, and services to be configured. The GitHub Actions workflow currently checks the Python backend and Terraform configuration; it does not provision infrastructure.

## Overview

InfraPulse is designed to demonstrate how common DevOps tools can work together:

1. **Provision** lab infrastructure using Terraform.
2. **Create virtual machines** locally with Vagrant and VirtualBox, or provision EC2 instances with the AWS Terraform configuration.
3. **Configure and deploy** nodes with Ansible playbooks and roles.
4. **Monitor** hosts and services using Nagios.
5. **View operational information** through the InfraPulse web dashboard and Flask API.
6. **Validate changes** with GitHub Actions CI.

## Architecture

```text
                       Developer
                           |
                       Git / GitHub
                           |
                 GitHub Actions (CI)
                           |
             +-------------+-------------+
             |                           |
       Terraform (local)           Terraform (AWS)
             |                           |
        Vagrant                         EC2
             |                           |
        VirtualBox                 AWS instances
             |                           |
             +-------------+-------------+
                           |
                         Ansible
                  (configuration/deploy)
                           |
             +-------------+-------------+
             |                           |
        Web application              Monitoring node
                                           |
                                         Nagios
                                           |
                                  Nagios status/logs
                                           |
                                  Flask REST API
                                           |
                                  InfraPulse Dashboard
```

The local and AWS Terraform configurations are separate deployment paths. Choose one for a lab run; AWS resources may incur charges.

## Technology stack

| Area | Tools | Purpose |
|---|---|---|
| Infrastructure as Code | Terraform | Defines nodes and generates inventory/configuration files |
| Local virtualisation | Vagrant, VirtualBox | Creates the local multi-VM lab |
| Cloud infrastructure | AWS, Terraform | Provisions EC2-based lab infrastructure |
| Configuration management | Ansible | Configures nodes and deploys the application |
| Monitoring | Nagios | Monitors hosts and services and supplies status/log information |
| Backend | Python, Flask | Provides dashboard API endpoints |
| Frontend | HTML, CSS, JavaScript | Displays infrastructure and monitoring information |
| CI | GitHub Actions | Runs backend tests and Terraform checks |

## Repository structure

```text
InfraPulse/
├── .github/
│   └── workflows/
│       └── ci.yml                 # GitHub Actions CI workflow
├── ansible/
│   ├── group_vars/
│   │   └── all/                   # Shared variables and Vault example
│   ├── playbooks/
│   │   ├── site.yml               # Main configuration workflow
│   │   ├── deploy_app.yml         # Application deployment
│   │   └── ping.yml               # Connectivity check
│   └── roles/
│       ├── common/
│       ├── dashboard/
│       ├── nagios/
│       └── webserver/
├── backend/
│   ├── app.py                     # Flask application entry point
│   ├── routes/
│   │   └── api.py                 # Dashboard API routes
│   ├── services/                  # Nagios, infrastructure and state services
│   ├── tests/                     # Backend tests
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── app.js
│   └── style.css
├── nagios/
│   ├── objects/
│   └── plugins/
├── scripts/
│   ├── copy_vagrant_keys.sh
│   └── failure_test.sh
├── terraform/
│   ├── aws/                       # AWS-specific Terraform configuration
│   ├── templates/                 # Local inventory template
│   └── generated/                 # Generated infrastructure snapshot
└── vagrant/
    └── Vagrantfile                # Local VM definitions
```

## Prerequisites

Install the tools required for the deployment path you intend to use:

- Git
- Python 3.11 or a compatible Python version
- Terraform
- Ansible
- Vagrant and VirtualBox for the local lab
- An AWS account and configured AWS credentials for the cloud lab

The local VM resource requirements depend on the number of VMs and their configured memory/CPU. Check available host RAM and disk space before starting the lab.

## Getting started

### 1. Clone the repository

```bash
git clone https://github.com/Geetanjalikhurana/InfraPulse.git
cd InfraPulse
```

### 2. Start the backend

Create and activate a Python virtual environment from the repository root:

**Windows PowerShell**
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
```

**Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

Run the Flask application:

```bash
python backend/app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser. The dashboard can load, but infrastructure and monitoring sections need the corresponding lab files and services to be available.

### 3. Local infrastructure with Vagrant

The local Terraform configuration generates the Vagrant node definition, Ansible inventory, and infrastructure snapshot. Review the variables before applying:

```bash
cd terraform
terraform init
terraform fmt -check
terraform validate
terraform plan
```

After reviewing the plan, apply it:

```bash
terraform apply
```

The local configuration can invoke `vagrant up` when `provision_vms` is enabled. To manage the VMs directly, go to the Vagrant directory:

```bash
cd ../vagrant
vagrant status
vagrant up
```

When you have finished with the local lab:

```bash
vagrant destroy
```

Review the Terraform destroy behaviour and current VM state before removing resources.

### 4. Configure the lab with Ansible

Review the generated inventory and shared variables. The main playbook configures the lab, monitoring node, and application deployment:

```bash
cd ansible
ansible-inventory -i inventory/terraform_hosts.ini --list
ansible-playbook -i inventory/terraform_hosts.ini playbooks/ping.yml
ansible-playbook -i inventory/terraform_hosts.ini playbooks/site.yml
```

Use the AWS-generated inventory instead when deploying to AWS. Ensure SSH access and the required privilege escalation are configured for each target.

### 5. AWS deployment (optional)

The AWS configuration is maintained separately under `terraform/aws`. Before applying it:

1. Configure AWS credentials using your preferred secure method.
2. Review `terraform/aws/terraform.tfvars.example` and provide the required values in a local `terraform.tfvars`.
3. Set `my_ip_cidr` to your own trusted public IP range rather than opening administrative ports to the internet.
4. Confirm the SSH public/private key paths and selected EC2 instance sizes.
5. Review estimated costs and the Terraform plan.

Then run:

```bash
cd terraform/aws
terraform init
terraform fmt -check
terraform validate
terraform plan
```

Apply only after reviewing the plan:

```bash
terraform apply
```

To remove the AWS lab when it is no longer needed:

```bash
terraform destroy
```

AWS resources can incur charges while running. Verify that the resources have been destroyed in the AWS console after cleanup.

## Dashboard API

The Flask backend exposes these read endpoints:

| Endpoint | Description |
|---|---|
| `GET /api/health` | Backend health check |
| `GET /api/status` | Nagios status information |
| `GET /api/alerts` | Alerts derived from the Nagios status |
| `GET /api/logs` | Nagios log information |
| `GET /api/infrastructure` | Infrastructure snapshot |
| `GET /api/configuration` | Latest Ansible run information |
| `GET /api/deployments` | Deployment history stored by the backend |

The deployment-record endpoint is:

`POST /api/deployments`

It requires an `X-API-Token` request header and a JSON body containing `version`, `target`, and `status` (`success` or `failed`). The optional `note` field is limited in length. Configure the same secret on the backend and in Ansible Vault; never commit real tokens or passwords.

## Secrets and configuration

- Keep real passwords, API tokens, private keys, and cloud credentials out of Git.
- Use Ansible Vault for sensitive Ansible variables. Start from `ansible/group_vars/all/vault.yml.example`, create your own encrypted `vault.yml`, and do not commit an unencrypted secrets file.
- Keep local `terraform.tfvars`, state files, generated secrets, and SSH private keys out of version control.
- Restrict dashboard and Nagios access to trusted networks.
- The AWS security group uses the configured `my_ip_cidr` for administrative HTTP/SSH/dashboard access; do not replace it with `0.0.0.0/0` for convenience.

## Continuous integration

The workflow in `.github/workflows/ci.yml` runs on pushes and pull requests. It currently:

- Installs backend Python dependencies and runs `pytest`.
- Initializes and validates the local Terraform configuration.
- Checks Terraform formatting.
- Initializes and validates the AWS Terraform configuration.

This CI workflow validates code; it does not automatically deploy the infrastructure.

Run the backend tests locally:

```bash
cd backend
pytest -q
```

## Troubleshooting

| Issue | What to check |
|---|---|
| Dashboard opens but shows unavailable monitoring data | Confirm Nagios is installed/running and the configured status/log paths are readable by the backend process |
| Ansible cannot connect to a VM | Check VM state, generated inventory, IP address, SSH key, username, and firewall rules |
| Terraform cannot find a required variable | Review the variables and example `terraform.tfvars` for the selected Terraform configuration |
| Vagrant cannot start a VM | Check that VirtualBox is installed, hardware virtualisation is enabled, and enough RAM/disk space is available |
| Deployment history is not recorded | Check the backend is running, `INFRAPULSE_API_TOKEN` matches the Ansible Vault value, and the monitoring host can reach the API |

## Project objectives

- Practise Infrastructure as Code and repeatable environment provisioning.
- Automate server configuration and application deployment.
- Integrate infrastructure monitoring with a central dashboard.
- Demonstrate a local virtualised workflow alongside an optional cloud workflow.
- Apply version control and automated validation to DevOps configuration.

## Future enhancements

Potential next steps include containerising the services, adding stronger authentication and role-based access to the dashboard, expanding automated integration tests, and adding deployment to a controlled CI/CD environment.

## Author

**Geetanjali Khurana**

GitHub: [@Geetanjalikhurana](https://github.com/Geetanjalikhurana)

---

If you find the project useful, feel free to explore the repository, raise an issue, or suggest an improvement.
