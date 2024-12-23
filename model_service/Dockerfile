FROM python:3.10

WORKDIR /model_service

COPY ./requirements.txt /model_service/requirements.txt

RUN pip install --no-cache-dir --upgrade -r /model_service/requirements.txt

COPY app/ /model_service/app/

ENV PYTHONPATH=/model_service/app

CMD ["python", "app/main.py"]

EXPOSE 81
