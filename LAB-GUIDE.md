# Lab guide: build and push an app image with Jenkins

**Scenario:** Lakeview Health developers send app files by hand, and an app that works on one computer often breaks on the next. The team wants one package that runs anywhere and a pipeline that builds it.

**Three parts, about 30, 60 and 15 minutes.**
**Cost while running: about 3 cents an hour** for the EC2 server and its public IP in Part 2. Parts 1 and 3 are free. Do Part 2 in one sitting and terminate the server at the end.

📸 = screenshot for the README. Redact account IDs, resource IDs and IPs.

## Before you start

- [ ] Docker Desktop, open and running.
- [ ] A Docker Hub account and a GitHub account.
- [ ] An AWS sign in that can manage EC2.
- [ ] Clone this repo into your labs folder.

## Part 1: The app in a container (30 min)

**1. Build the image.**
```bash
cd app
docker build -t flask-app .
```
📸 the build output.

*Why:* The Dockerfile lists the steps. The dot means "use the files in this folder".

**2. Run it.**
```bash
docker run -p 5000:5000 flask-app
```
Open `http://localhost:5000`. Expect `Hello from Dockerized Flask App!`. 📸 the page and the terminal.

*Why:* The first 5000 is your computer. The second is the container. On a Mac, if port 5000 is taken, use `-p 5001:5000` and open port 5001.

**3. Stop it** with Ctrl+C.

**4. Put the app on GitHub.** Create a repo named `flask-app` with a `main` branch and add the three files from `app/` at the top level.

*Why:* Jenkins downloads the code from there.

## Part 2: Jenkins builds it (60 min)

**5. Launch the server.** EC2 console > **Launch instances**:
- Name: `Jenkins-Server`
- AMI: Amazon Linux 2023. Size: `t3.small`
- Key pair: create one
- Security group: SSH (22) and custom TCP 8080, **both from My IP**

📸 the instance running.

*Why:* Jenkins needs more memory than a `t3.micro` has. The lab run left these ports open to everyone. Use My IP instead.

**6. Install Docker.** Sign in with SSH, then:
```bash
sudo yum update -y
sudo yum install docker -y
sudo systemctl enable --now docker
sudo usermod -aG docker ec2-user
exit
```
Sign in again and check:
```bash
docker --version
docker ps
```
📸

*Why:* `usermod` lets your user run Docker without `sudo`. It takes effect at the next sign in.

**7. Build Jenkins with the Docker command inside.** Copy `jenkins/Dockerfile` to an empty folder on the server named `my-jenkins`, then:
```bash
cd my-jenkins
docker build -t my-jenkins .
```
📸

*Why:* The stock Jenkins image has no `docker` command, so `docker build` would fail in the pipeline.

**8. Start Jenkins.**
```bash
docker run -d --name jenkins -p 8080:8080 -v jenkins_home:/var/jenkins_home -v /var/run/docker.sock:/var/run/docker.sock --group-add $(stat -c '%g' /var/run/docker.sock) my-jenkins
```

| Piece | Why |
| --- | --- |
| `-d` | Runs in the background |
| `-p 8080:8080` | The Jenkins web page |
| `-v jenkins_home:...` | Keeps settings if the container is replaced |
| `-v /var/run/docker.sock:...` | Lets Jenkins use the server's Docker engine |
| `--group-add ...` | Gives Jenkins permission to use that socket |

Check that Docker works from inside:
```bash
docker exec jenkins docker ps
```
Expect the `jenkins` container in the list. 📸

**9. Set up Jenkins.** Open `http://SERVER_PUBLIC_IP:8080`. Get the first password:
```bash
docker exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
```
Install the suggested plugins and create your admin user.

**10. Save the Docker Hub login.** In Docker Hub, create an access token with **Read & Write** and an expiry date. In Jenkins: **Manage Jenkins** > **Credentials** > **Global** > **Add Credentials**:
- Kind: Username with password
- Username: your Docker Hub name. Password: the token
- ID: `dockerhub-credentials-id`

📸 the list, which hides the token.

*Why:* The pipeline finds the login by this exact ID. The token never goes in the code.

**11. Create the pipeline.** **New Item** > `docker-build` > **Pipeline**. Paste `jenkins/Jenkinsfile`. Change the GitHub and Docker Hub names to yours. Save.

**12. Build Now.** Open the build, then **Console Output**. Expect `Login Succeeded` and `Finished: SUCCESS`. 📸 the green build, the log and the image on Docker Hub.

**13. Clean up.**
- Terminate `Jenkins-Server`. Expect **Terminated**. 📸
- Delete the key pair and the security group.
- Delete the Docker Hub token.

## Part 3: The Kubernetes files (15 min)

**14. Read the two files in `k8s/`.**
- `deployment.yaml` keeps five Pods running and replaces any that die.
- `service.yaml` gives them one address and finds them by the label `app: my-app`.

*Why:* If the labels don't match, the Service finds no Pods and the page never loads.

**15. Try them (optional, not done in this lab).** Turn on Kubernetes in Docker Desktop, then:
```bash
kubectl apply -f k8s/
kubectl get pods
kubectl delete -f k8s/
```
Expect five Pods. Running it locally costs nothing.
