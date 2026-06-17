FROM rasa/rasa:3.6.21

WORKDIR /app

COPY . .

EXPOSE 5005

CMD ["run", "--enable-api", "--cors", "*"]