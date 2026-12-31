#!/usr/bin/env bash
# Create the "releases" store, and a Jenkins account that can only use that store
set -euo pipefail
API=http://localhost:8081/service/rest/v1

if kubectl -n toolchain get secret nexus-publisher >/dev/null 2>&1; then
  echo "Already set up"
  exit 0
fi

read -rsp "Nexus admin password (nothing shows while you type): " admin_password
echo
escaped=$(printf '%s' "$admin_password" | sed 's/[\\"]/\\&/g')

nexus() {
  curl --silent --show-error --fail-with-body \
    --config <(printf 'user = "admin:%s"\n' "$escaped") \
    --header "Content-Type: application/json" "$@"
}

nexus "$API/status/check" >/dev/null
echo "Signed in"

# allow_once: a stored version can never be replaced
if ! nexus "$API/repositories/releases" >/dev/null 2>&1; then
  nexus "$API/repositories/pypi/hosted" --data '{
    "name": "releases", "online": true,
    "storage": {"blobStoreName": "default", "strictContentTypeValidation": true,
                "writePolicy": "allow_once"}}'
fi
echo "Store is ready"

if ! nexus "$API/security/roles/publisher" >/dev/null 2>&1; then
  nexus "$API/security/roles" --data '{
    "id": "publisher", "name": "publisher", "description": "Add packages to releases",
    "privileges": ["nx-repository-view-pypi-releases-browse",
                   "nx-repository-view-pypi-releases-read",
                   "nx-repository-view-pypi-releases-add",
                   "nx-repository-view-pypi-releases-edit"],
    "roles": []}' >/dev/null
fi
echo "Role is ready"

password=$(openssl rand -hex 24)
nexus "$API/security/users" --data @- >/dev/null <<JSON
{"userId": "jenkins", "firstName": "Jenkins", "lastName": "Builds",
 "emailAddress": "jenkins@example.com", "password": "$password",
 "status": "active", "roles": ["publisher"]}
JSON
printf '%s' "$password" | kubectl -n toolchain create secret generic nexus-publisher \
  --from-file=password=/dev/stdin
echo "Done"
