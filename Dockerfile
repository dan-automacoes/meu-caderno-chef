ARG BUILD_FROM=python:3.12-alpine
FROM ${BUILD_FROM}
ENV PYTHONUNBUFFERED=1 DATA_DIR=/data
WORKDIR /app
RUN mkdir -p /app/www /data/uploads
COPY index.html /app/www/index.html
COPY icon.png /app/www/icon.png
COPY logo.png /app/www/logo.png
COPY jspdf.umd.min.js /app/www/jspdf.umd.min.js
COPY server.py /app/server.py
EXPOSE 8099
CMD ["python", "/app/server.py"]
