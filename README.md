# InfraPulse

Automated multi-tier web application deployment and infrastructure monitoring using
**Terraform, Ansible and Nagios**, with a dark web dashboard (Flask + vanilla JS).

Author: Geetanjali (12323935), B.Tech CSE, Lovely Professional University
Guide: Mr. Vineet Kaundal

> **Status:** code is written but has not yet been run end to end on a real lab.
> Do not record any test as passed, or any time as measured, until you have
> executed it yourself (see Appendix C of the report).

## Architecture

| Tool | Responsibility in this repo |
|------|-----------------------------|
| Terraform | Owns the desired lab definition (`nodes` variable). Generates `vagrant/nodes.json`, the Ansible inventory and `terraform/generated/infra.json`, and runs `vagrant up`. |
| Vagrant + VirtualBox | Creates the 3 Ubuntu VMs (web1, web2, monitor). |
| Ansible | Baseline setup (packages, time sync), Nginx and app deployment, Nagios Core and the dashboard. Re-run the playbook to bring servers back to the intended state. |
| Nagios Core | Checks PING/SSH on all hosts, HTTP on web nodes, disk on the monitor node. |
| Dashboard | Read-only view of Nagios `status.dat`, deployment history, the last Ansible run and the Terraform node list. Shows "Unavailable" or "stale" instead of fake values. |

| VM | IP | Role |
|----|----|------|
| web1 | 192.168.56.11 | Nginx app |
| web2 | 192.168.56.12 | Nginx app |
| monitor | 192.168.56.13 | Nagios + dashboard (port 5000) |

## Prerequisites

VirtualBox, Vagrant, Terraform >= 1.5, and Ansible. Ansible does not run
natively on Windows: use **WSL2** (install Ansible there). If you run Terraform and
Vagrant on Windows and Ansible in WSL, run `scripts/copy_vagrant_keys.sh` from WSL
pointing at the repo's `vagrant/` folder.

Total VM memory is about 2 GB. To use fewer VMs, remove `web2` from the `nodes`
variable (or in `terraform/terraform.tfvars`).

## Steps

```bash
# 1. Provision (writes vagrant/nodes.json + inventory, runs vagrant up)
cd terraform
terraform init
terraform fmt && terraform validate
terraform plan
terraform apply

# 2. Let Ansible reach the VMs
cd ..
scripts/copy_vagrant_keys.sh
cd ansible
cp group_vars/all/vault.yml.example group_vars/all/vault.yml   # edit values
ansible-vault encrypt group_vars/all/vault.yml
ansible-playbook playbooks/ping.yml --ask-vault-pass

# 3. Configure everything and deploy the app
ansible-playbook playbooks/site.yml --ask-vault-pass
```

Open:
- Dashboard: http://192.168.56.13:5000
- Nagios: http://192.168.56.13/nagios4/ (user `nagiosadmin`, password from your vault file)
- App: http://192.168.56.11 and http://192.168.56.12

## Failure and recovery test

```bash
cd vagrant
../scripts/failure_test.sh web1
```

Stops Nginx on `web1`, waits for Nagios to report HTTP as CRITICAL, restarts Nginx,
waits for OK, and prints the **measured** detection and recovery times. Save the
output as evidence. Nothing restarts Nginx automatically, so recovery here is the
script's manual restart.

## Optional: run the lab on AWS (Mumbai, ap-south-1)

Same Ansible and Nagios code; only the provisioning changes. Here Terraform
really creates the servers (EC2 instances, key pair, security group).

```bash
# 0. One-time: create an SSH key and an AWS access key (IAM user), then
aws configure                        # or export AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY
ssh-keygen -t ed25519 -f ~/.ssh/infrapulse_aws

# 1. Create the servers
cd terraform/aws
cp terraform.tfvars.example terraform.tfvars   # put your own public IP in it
terraform init
terraform plan
terraform apply

# 2. Configure them (the inventory was generated for you)
cd ../../ansible
cp group_vars/all/vault.yml.example group_vars/all/vault.yml
ansible-vault encrypt group_vars/all/vault.yml
ansible-playbook -i inventory/aws_hosts.ini playbooks/ping.yml --ask-vault-pass
ansible-playbook -i inventory/aws_hosts.ini playbooks/site.yml --ask-vault-pass

# 3. ALWAYS tear down when you stop working, to avoid charges
cd ../terraform/aws
terraform destroy
```

Notes:
- Only your IP (`my_ip_cidr`) can reach SSH, HTTP and the dashboard. Update it and run `terraform apply` if your IP changes.
- Nodes talk to each other on private IPs (Nagios checks). Public IPs change if an instance is stopped and started.
- `scripts/failure_test.sh` is written for Vagrant. On AWS, stop Nginx on a web node over SSH and watch the Nagios page.
- Check current AWS pricing and free-tier terms for your account before you apply. A running lab is billed per hour.
- This AWS configuration has not been applied or validated yet.

## Run the dashboard locally (development)

```bash
cd backend
pip install -r requirements.txt
pytest
python app.py          # http://127.0.0.1:5000
```

Without Nagios files present, the dashboard correctly shows each page as
"Unavailable". Point `NAGIOS_STATUS_FILE` at a copy of a real `status.dat` to try it.

## API

| Endpoint | Purpose |
|----------|---------|
| GET /api/health | Backend liveness |
| GET /api/status | Hosts and services from Nagios |
| GET /api/alerts | Non-OK hosts/services |
| GET /api/logs | Last 100 lines of nagios.log |
| GET /api/infrastructure | Node list from the Terraform snapshot |
| GET /api/configuration | Last Ansible site.yml run |
| GET/POST /api/deployments | History / record (POST needs `X-API-Token`) |

## Security notes

- Secrets live in an Ansible Vault file that is git-ignored in its unencrypted form. Never commit `*.tfstate`, keys or `.env`.
- The dashboard has no user login yet and listens on the host-only lab network. Role-based access control is listed as future work in the report.
- The API never executes shell commands from the browser.

## Known things to verify on your machine

- Nagios package paths and the `generic-host`/`generic-service` templates are for Ubuntu 22.04 (`nagios4`). Check `/etc/nagios4/conf.d` after install.
- Pin and record the actual tool versions in your final report (Appendix A).

## Repository layout

```
frontend/   dashboard UI          backend/   Flask API + tests
terraform/  lab definition (aws/ = cloud)   ansible/   inventory, playbooks, roles
nagios/     notes for extra objects/plugins vagrant/   Vagrantfile
scripts/    key copy + failure test
```
