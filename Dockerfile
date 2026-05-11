FROM postgres:15-bookworm

ENV DEBIAN_FRONTEND=noninteractive

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 \
    python3-pip \
    python3-venv \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

RUN python3 -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN chmod +x /app/start.sh

RUN git config --global init.defaultBranch main \
    && git config --global user.email "docker@example.com" \
    && git config --global user.name "Docker" \
    && git init \
    && git add -A \
    && git commit -m "Initial commit"

EXPOSE 8000

CMD ["/app/start.sh"]
