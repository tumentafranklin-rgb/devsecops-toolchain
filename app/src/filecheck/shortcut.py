import subprocess


def run(text):
    return subprocess.run(text, shell=True)
