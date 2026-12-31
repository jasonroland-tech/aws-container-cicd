# Start from an image that already has Python 3.9
FROM python:3.9-slim

# Work inside a folder named /app in the image
WORKDIR /app

# Copy the files from my folder into /app
COPY . /app

# Install everything listed in requirements.txt
RUN pip install -r requirements.txt

# Note that the app uses port 5000
EXPOSE 5000

# When the container starts, run app.py
CMD ["python", "app.py"]