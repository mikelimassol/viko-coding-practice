FROM python:3.14-slim
RUN useradd --system --no-create-home --uid 10001 runner
COPY supervisor.py harness.py /opt/harness/
USER 10001:10001
ENTRYPOINT ["python", "-I", "-S", "/opt/harness/supervisor.py"]
