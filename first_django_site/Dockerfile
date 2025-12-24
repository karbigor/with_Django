FROM python:3.11-slim

WORKDIR /app

RUN pip install --upgrade pip 'poetry==2.2.1'
RUN poetry config virtualenvs.create false --local
COPY . .
RUN poetry install



