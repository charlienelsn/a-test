FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends build-essential libpq-dev && rm -rf /var/lib/apt/lists/*

RUN pip install --upgrade pip

# Copy all files to /app (this is the build context root when rootDirectory is set)
COPY . /app/
# Intelligent subdirectory detection and auto-fix (Orbit intelligence layer)
  # This handles cases where Railway's build context is repo root but app is in subdirectory
  # Future: This can be extended by agents to handle more complex structures (monorepos, etc.)
  RUN if ! ([ -f /app/manage.py ]); then \
        echo "=== Orbit: App files not in /app/, searching subdirectories ===" && \
        found_dir="" && \
        for dir in /app/*/; do \
          if [ -d "$dir" ] && ([ -f "$dir/manage.py" ]); then \
            echo "=== Orbit: Found app in $dir, moving to /app/ ===" && \
            found_dir="$dir" && \
            mv "$dir"* /app/ 2>/dev/null || true && \
            mv "$dir".* /app/ 2>/dev/null || true && \
            rmdir "$dir" 2>/dev/null || true && \
            break; \
          fi; \
        done && \
        if [ -z "$found_dir" ] && ! ([ -f /app/manage.py ] || [ -f /app/settings.py ] || [ -f /app/wsgi.py ] || [ -f /app/asgi.py ]); then \
          echo "ERROR: Could not find Django app (looking for manage.py). Please ensure your Django project is properly structured." && \
          echo "This may indicate an unsupported project structure. Please check your repository layout." && \
          exit 1; \
        fi; \
      fi

# Verify file structure for debugging
RUN echo "=== Verifying file structure ===" && \
    ls -la /app/ && \
    echo "=== Checking for testproject ===" && \
    (ls -la /app/testproject/ || echo "ERROR: testproject directory not found!") && \
    echo "=== Checking for manage.py ===" && \
    (ls -la /app/manage.py || echo "ERROR: manage.py not found!") && \
    echo "=== Python sys.path ===" && \
    python -c "import sys; print('\n'.join(sys.path))" && \
    echo "=== Current directory contents ===" && \
    python -c "import os; print('CWD:', os.getcwd()); print('Files:', '\n'.join(os.listdir('.')))"

# Install dependencies if requirements.txt exists
RUN if [ -f requirements.txt ]; then pip install -r requirements.txt; fi

# Always install gunicorn for Django production
RUN pip install gunicorn

# Ensure Python can find the Django project
ENV PYTHONPATH=/app:$PYTHONPATH
ENV DJANGO_SETTINGS_MODULE=testproject.settings

# Run Django management commands if manage.py exists
RUN if [ -f manage.py ]; then python manage.py collectstatic --noinput || true; fi
RUN if [ -f manage.py ]; then python manage.py migrate --noinput || true; fi

EXPOSE 8000

WORKDIR /app

CMD ["sh", "-c", "sh -c cd /app && export PYTHONPATH=/app:$PYTHONPATH && gunicorn testproject.wsgi --bind 0.0.0.0:${PORT:-8000}"]