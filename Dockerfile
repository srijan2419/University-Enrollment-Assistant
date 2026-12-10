FROM python:3.12-slim-bookworm
WORKDIR /srv
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 TOKENIZERS_PARALLELISM=false OPENBLAS_NUM_THREADS=1
ARG PIP_NO_INDEX
ARG PIP_FIND_LINKS
ARG MODEL_CACHE
COPY requirements.lock /srv/requirements.lock
RUN python -m pip install --no-cache-dir -r requirements.lock
COPY app /srv/app
COPY tools /srv/tools
COPY data /srv/data
COPY tests /srv/tests
RUN python -m tools.fetch_models && python -m tools.build
USER 65532:65532
EXPOSE 8080
CMD ["python","-m","app.serve"]
