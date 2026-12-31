FROM jenkins/jenkins:2.580.3-lts-jdk21

# Plugins are baked in, so every Jenkins we start is the same
COPY plugins.txt /usr/share/jenkins/ref/plugins.txt
RUN jenkins-plugin-cli --plugin-file /usr/share/jenkins/ref/plugins.txt

# Settings come from a file, so the setup wizard is not needed
ENV JAVA_OPTS="-Xmx768m -Djenkins.install.runSetupWizard=false"
ENV CASC_JENKINS_CONFIG=/config/jenkins.yaml
