# DevSecOps Toolchain

Jenkins and Nexus on Kubernetes. Code is tested and scanned, and **only what
passes is stored for release**.

This is a personal project that runs on one computer.

## How it works

```mermaid
flowchart LR
    G[GitHub] --> S[Look for passwords]
    subgraph J[Jenkins: a temporary machine for each build]
        S --> T[Test] --> C[Scan the code] --> P[Scan the packages] --> B[Build]
    end
    B --> N[(Nexus)]
    C -->|problem found| X[Stop: nothing is stored]
```

The app is `filecheck`, a small Python tool that finds files that were changed,
removed or added in a folder.

## Blocking a bad release

I added a function that runs any text as a command (`shell=True`).
**All 6 tests still passed**, but the code scan rated it High and stopped the build.

![Jenkins build 2 failed and the Nexus stage was skipped](docs/jenkins-blocked.png)

| Build | Result | Stored in Nexus |
|---|---|---|
| 1 | Passed | 1.0.1 |
| 2 | Stopped by the code scan | nothing |
| 3 | Passed after `git revert` | 1.0.3 |

![Nexus holds 1.0.1 and 1.0.3, but not 1.0.2](docs/nexus-releases.png)

I also tried to upload a different 1.0.3, and Nexus refused it.

## Security choices

- **Jenkins is set up from code**, with fixed versions for Jenkins and its main plugins.
- **Nothing builds on Jenkins itself.** Each build gets a new machine that is deleted afterward.
- **Builds run in their own namespace**, away from the Jenkins and Nexus passwords. Jenkins can manage pods only there.
- **Jenkins has its own Nexus account** that can use only the `releases` store.
- **A stored version cannot be replaced**, and each build gets its own version number.
- **Containers run without root** and without extra Linux capabilities.
- **Passwords are random** and kept in Kubernetes secrets, not in this repository.

## Run it

You need Docker, kind, kubectl, and about 6 GB of free memory.

```bash
kind create cluster --config cluster.yaml
kubectl create namespace toolchain
kubectl apply -f nexus/nexus.yaml
kubectl -n toolchain rollout status deployment/nexus --timeout=12m
kubectl -n toolchain exec deploy/nexus -- cat /nexus-data/admin.password
kubectl -n toolchain port-forward svc/nexus 8081:8081
```

Sign in at http://localhost:8081 as `admin` and finish the short setup. Leave that
terminal open, and use another one for the rest:

```bash
./nexus/setup.sh
docker build -t toolchain-jenkins:1 jenkins
kind load docker-image toolchain-jenkins:1 --name toolchain
kubectl -n toolchain create secret generic jenkins-admin --from-literal=password="$(openssl rand -hex 16)"
kubectl -n toolchain create configmap jenkins-config --from-file=jenkins/jenkins.yaml
kubectl apply -f jenkins/kubernetes.yaml
kubectl -n toolchain rollout status deployment/jenkins --timeout=6m
kubectl -n toolchain port-forward svc/jenkins 8082:8080
```

Open http://localhost:8082 and build `filecheck`.

## Limits

- Builds are started by hand. A real setup would start them on every change.
- Connections inside the cluster use HTTP. A real setup would use HTTPS.
- Nexus and Jenkins are not backed up, and there is only one of each.
- The build containers are downloaded by version tag, not by exact fingerprint.
- Nexus runs with less memory than its maker recommends.

I built this with help from an AI assistant, and ran and tested each step myself.
