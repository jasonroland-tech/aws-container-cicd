# Lakeview App Delivery: Docker Image Built and Pushed by Jenkins

> **Loom walkthrough:** _link coming soon_ · **Status:** built and tested. The Kubernetes files are written, not deployed

**AWS Lab 4 of the Lakeview Health cloud engineering series.**

Lakeview Health developers send app files by hand, and an app that works on one computer often breaks on the next. This repo packs the app into a Docker image, then uses a Jenkins pipeline on EC2 to build that image and push it to Docker Hub with one click. It also holds the Kubernetes files for running five copies.

## What this proves

| Skill | Evidence |
| --- | --- |
| Containers | A Python web app packed into an image and run on a laptop ([`Dockerfile`](app/Dockerfile)) |
| CI/CD pipeline | Checkout, build and push, green on the first run ([`Jenkinsfile`](jenkins/Jenkinsfile)) |
| Custom images | Jenkins image extended with the Docker command ([`jenkins/Dockerfile`](jenkins/Dockerfile)) |
| Linux on AWS | Docker and Jenkins installed and running on an EC2 server |
| Secret handling | The Docker Hub token lives in Jenkins and never appears in code or logs ([screenshot 09](screenshots/09-pipeline-output.png)) |
| Kubernetes basics | A Deployment with five replicas and a Service that finds them by label ([`k8s/`](k8s)) |

## Design

```
GitHub (flask-app) ──▶ Jenkins container on EC2 ──▶ Docker Hub
                          │  1. Checkout
                          │  2. docker build
                          │  3. docker push
                          ▼
                  Docker engine on the EC2 server
                  (shared with Jenkins through docker.sock)

Written, not deployed:
Service (port 80) ──▶ Deployment: 5 Pods with the label app: my-app
```

The image is the **package**. Jenkins **builds and ships** it. Kubernetes would **keep it running**.

## Decisions and trade-offs

| Chose | Instead of | Why | Production would |
| --- | --- | --- | --- |
| Sharing the server's Docker engine with Jenkins | A separate build server | One small server is enough for a lab | Use separate build agents, because access to `docker.sock` is close to root on the server |
| Token saved in Jenkins | Token in the Jenkinsfile | Anyone who can read the code would see it | Use a short lived token and a credential helper |
| Docker Hub, public image | Amazon ECR | Simple, and the app holds nothing private | Use a private ECR repo with image scanning |
| Ports 22, 80 and 8080 open to any address | My IP only | Quick to reach for a short lab. **I would not repeat this** | Close SSH, use Session Manager, and put Jenkins behind a VPN or a load balancer with HTTPS |
| `python:3.9-slim` | A newer Python | It matched the lab | Use a supported version. Python 3.9 no longer gets security fixes |
| The `latest` tag | A tag per build | One build, one image | Tag each image with the commit, so a rollback is easy |

## Results

| Test | Expected | Result |
| --- | --- | --- |
| Build the app image | Build finishes | ✅ 9 of 9 steps, 6.2 seconds (01) |
| Run it and open the page | App answers | ✅ `GET / 200` and the page in the browser (02, 02a) |
| Install Docker on EC2 | Docker answers without `sudo` | ✅ Docker 25.0.14 (04) |
| Build Jenkins with the Docker command | Image built | ✅ 8 of 8 steps (05) |
| Use Docker from inside Jenkins | `docker ps` works | ✅ Lists the running Jenkins container (06) |
| Run the pipeline | All stages pass | ✅ Build 1 green in 22 seconds (08) |
| Sign in and push without showing the token | Token masked | ✅ `echo ****`, `Login Succeeded`, `Finished: SUCCESS` (09) |
| Image on Docker Hub | Listed | ✅ `flask-app`, pushed 2 minutes earlier (10) |

**Not captured:** the [test and deploy pipeline](jenkins/Jenkinsfile.test-deploy) and the [Kubernetes files](k8s) were written but not run. The Kubernetes files use the stock `nginx` image, not the app. The security scan also flags that the containers run as root, which is the next thing to fix. The server teardown has no screenshot.

## Screenshots

Redacted: resource IDs, IPs, host names and browser bars.

| # | Shows |
| --- | --- |
| 01 | App image built on a laptop |
| 02, 02a | Container running, and the page in the browser |
| 03 | Jenkins server running on EC2 |
| 04 | Docker installed on the server |
| 05 | Jenkins image built with the Docker command added |
| 06 | Docker working from inside the Jenkins container |
| 07 | Docker Hub login saved in Jenkins |
| 08 | First build green |
| 09 | Pipeline log: login, push, success |
| 10 | Image on Docker Hub |
| 11 | Second pipeline: build, test, deploy (not run) |
| 12, 13 | Kubernetes Deployment and Service files |

## What I learned

- **The Jenkins image has no Docker command.** Mounting `docker.sock` gives Jenkins the engine, but it still needs the command to talk to it. A two line Dockerfile adds it.
- **The order in `-p` matters.** It is your computer first, then the container. `-p 3000:5000` means you open port 3000.
- **`RUN` and `CMD` happen at different times.** `RUN` works while the image is built. `CMD` works when the container starts.
- **A Deployment and a Service do different jobs.** The Deployment replaces Pods that die. The Service gives people one address to reach them.
- **Masked in the log is not the same as safe.** Jenkins hid the token, but Docker warned that it saved the login unencrypted on the server. A credential helper fixes that.

## Explain it three ways

- **To engineers:** A declarative Jenkins pipeline checks out the repo, builds the image on the host's Docker engine through a mounted socket, and pushes it to Docker Hub with a token from the Jenkins credential store.
- **To managers:** Releasing the app is now one button with a log, instead of steps in one person's head. Every release is built the same way.
- **To executives:** The same tested package runs everywhere, which lowers the risk of a release breaking. Updates reach staff faster and with less manual work.

## Engineering standards

- **Every push:** the app image is built and opened, the Kubernetes files are checked against the official schema, and a Trivy scan for misconfigurations and committed secrets, published to the repo's Security tab.
- **Changes go through pull requests** with a template (what and why, testing, risk and rollback, security impact) and a CODEOWNERS file.

## Run it

See [LAB-GUIDE.md](LAB-GUIDE.md). Built on [aws-landing-zone](https://github.com/jasonroland-tech/aws-landing-zone).

---

## Lakeview Health cloud engineering series

| # | Project | Focus |
| --- | --- | --- |
| 1 | [aws-landing-zone](https://github.com/jasonroland-tech/aws-landing-zone) | Organizations, SCPs, org CloudTrail, Okta sign in |
| 2 | [aws-app-platform](https://github.com/jasonroland-tech/aws-app-platform) | VPC, ECS Fargate, ALB with WAF, Multi AZ RDS |
| 3 | [aws-terraform-ansible](https://github.com/jasonroland-tech/aws-terraform-ansible) | Terraform modules, EC2, S3, Ansible, nginx |
| 4 | **aws-container-cicd** (this repo) | Docker, Jenkins pipeline, Kubernetes manifests |
| 5 | [aws-vpc-mysql](https://github.com/jasonroland-tech/aws-vpc-mysql) | VPC, public and private subnets, Linux, MySQL |
| 6 | [aws-iam-access](https://github.com/jasonroland-tech/aws-iam-access) | IAM users, groups, roles, custom policy, MFA |

Identity and access management labs: see the [identity lab series](https://github.com/jasonroland-tech/active-directory-lab#lakeview-health-identity-lab-series).
