# Dockerfile
FROM bookkeepai-base:latest

EXPOSE 8000


WORKDIR /app/Book_Keep_Backend

# Install Python deps first (layer caching)
COPY Book_Keep_Backend/requirements.txt .
RUN pip install --upgrade pip \
    && pip install  -r requirements.txt

# Copy app
COPY Book_Keep_Backend /app/Book_Keep_Backend


#USER root
#RUN chown -R appuser:appuser /app
#USER appuser

# Ensure pip binaries installed for appuser are in PATH
ENV PATH="/home/appuser/.local/bin:$PATH"
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "-k", "uvicorn.workers.UvicornWorker", "main:app"]
