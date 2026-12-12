FROM mcr.microsoft.com/devcontainers/python:1-3.12-bookworm

USER root
COPY requirements.txt /tmp/hotel-requirements.txt
RUN python -m pip install --no-cache-dir -r /tmp/hotel-requirements.txt
