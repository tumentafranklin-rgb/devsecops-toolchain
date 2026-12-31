pipeline {
  agent {
    kubernetes {
      defaultContainer 'python'
      yaml '''
        apiVersion: v1
        kind: Pod
        spec:
          automountServiceAccountToken: false
          securityContext:
            runAsNonRoot: true
            runAsUser: 1000
            runAsGroup: 1000
            fsGroup: 1000
            seccompProfile:
              type: RuntimeDefault
          containers:
            - name: python
              image: python:3.14-slim
              command: [sleep]
              args: [infinity]
              env:
                - name: HOME
                  value: /tmp
              securityContext:
                allowPrivilegeEscalation: false
                capabilities:
                  drop: [ALL]
              resources:
                requests:
                  memory: 256Mi
                limits:
                  memory: 1Gi
            - name: trivy
              image: aquasec/trivy:0.77.0
              command: [sleep]
              args: [infinity]
              env:
                - name: TRIVY_CACHE_DIR
                  value: /tmp/trivy
              securityContext:
                allowPrivilegeEscalation: false
                capabilities:
                  drop: [ALL]
              resources:
                requests:
                  memory: 128Mi
                limits:
                  memory: 512Mi
      '''
    }
  }

  options {
    timeout(time: 15, unit: 'MINUTES')
    disableConcurrentBuilds()
  }

  environment {
    VERSION = "1.0.${BUILD_NUMBER}"
  }

  // The stages run in order, so any failure stops the release
  stages {
    stage('Look for passwords') {
      steps {
        container('trivy') {
          sh 'trivy fs --scanners secret --exit-code 1 --no-progress .'
        }
      }
    }

    stage('Install tools') {
      steps {
        sh '''
          python -m venv .venv
          .venv/bin/pip install --quiet --requirement app/requirements-dev.txt
        '''
      }
    }

    stage('Test') {
      steps {
        sh '.venv/bin/python -m pytest -q app'
      }
    }

    stage('Scan the code') {
      steps {
        sh '.venv/bin/bandit -q -r app/src'
      }
    }

    stage('Scan the packages') {
      steps {
        sh '.venv/bin/pip-audit --requirement app/requirements-dev.txt'
      }
    }

    stage('Build') {
      steps {
        sh '''
          sed -i "s/^version = .*/version = \\"$VERSION\\"/" app/pyproject.toml
          .venv/bin/python -m build --wheel --outdir dist app
          sha256sum dist/*.whl
        '''
      }
    }

    stage('Store in Nexus') {
      steps {
        withCredentials([usernamePassword(credentialsId: 'nexus',
            usernameVariable: 'TWINE_USERNAME', passwordVariable: 'TWINE_PASSWORD')]) {
          sh '''
            .venv/bin/twine upload --non-interactive --disable-progress-bar \
              --repository-url http://nexus.toolchain:8081/repository/releases/ dist/*.whl
          '''
        }
      }
    }
  }
}
