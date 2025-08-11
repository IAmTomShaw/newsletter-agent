FROM python:3.13

# Set working directory
WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Install Playwright and browsers
RUN pip install playwright && playwright install --with-deps

# Copy the application code
COPY . .

# Create tmp directory and set permissions
RUN mkdir -p /app/tmp && chmod -R 777 /app/tmp

RUN mkdir -p /app/temp && chmod -R 777 /app/temp

# Expose the port FastAPI will run on
EXPOSE 8000

# Command to run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]