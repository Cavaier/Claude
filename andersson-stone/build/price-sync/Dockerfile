# Build context: andersson-stone/build
FROM mcr.microsoft.com/playwright:v1.63.0-noble
RUN apt-get update && apt-get install -y --no-install-recommends python3 ca-certificates && rm -rf /var/lib/apt/lists/*
WORKDIR /app
RUN npm init -y >/dev/null && PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm install --no-audit --no-fund playwright@1.63.0
COPY gads.py ./
COPY feed/langs.py feed/
COPY price-sync/*.py price-sync/*.js price-sync/*.sh price-sync/
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
CMD ["bash", "price-sync/job.sh"]
