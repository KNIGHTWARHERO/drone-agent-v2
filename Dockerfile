FROM node:22-slim AS web
WORKDIR /web
COPY web/package*.json ./
RUN npm ci
COPY web .
RUN npm run build
FROM python:3.12-slim
RUN apt-get update && apt-get install -y libgl1 libglib2.0-0
WORKDIR /app
RUN pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY *.py ./
COPY --from=web /web/dist web/dist
CMD ["uvicorn","app:app","--host","0.0.0.0","--port","7860"]
