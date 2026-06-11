# Use a Python 3.10 slim base image
FROM python:3.10-slim

# Prevent interactive prompts during package installations
ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies (build-essential, git, curl, and ffmpeg are required)
RUN apt-get update && apt-get install -y \
    ffmpeg \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Set working directory inside the container
WORKDIR /app

# Copy the requirements file first to take advantage of Docker caching
COPY Requirements.txt .

# Install dependencies (reduce image size using --no-cache-dir)
RUN pip install --no-cache-dir -r Requirements.txt

# Copy the rest of the application code
COPY . .

# Set Whisper model environment variable to use 'tiny' by default in the container
# to prevent memory issues (RAM limits on Render)
ENV WHISPER_MODEL=tiny

# Pre-download Whisper model and sentence-transformer embedding model during build.
# This avoids downloading them at runtime, reducing request latency and timeout errors.
RUN python -c "import whisper; whisper.load_model('tiny')" && \
    python -c "from langchain_community.embeddings import HuggingFaceEmbeddings; HuggingFaceEmbeddings(model_name='all-MiniLM-L6-v2', model_kwargs={'device': 'cpu'})"

# Expose port (Streamlit defaults to 8501, but we dynamically run on $PORT)
EXPOSE 8501

# Command to run the Streamlit app.
# We bind Streamlit to the PORT environment variable provided by Render.
CMD ["sh", "-c", "streamlit run app.py --server.port ${PORT:-8501} --server.address 0.0.0.0"]
