FROM python:3.13.1-alpine3.20@sha256:7788ec80bdacc4736a50adce4c3711581e83650a8895c6dbf202caf4af7a3270
COPY tools/synthetic-smtp-receiver.py /opt/opla/synthetic-smtp-receiver.py
RUN chmod 0555 /opt/opla/synthetic-smtp-receiver.py
USER 65532:65532
ENTRYPOINT ["python3", "/opt/opla/synthetic-smtp-receiver.py"]
