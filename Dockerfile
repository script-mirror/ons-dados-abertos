FROM python:3.13

WORKDIR /app

RUN apt-get update && apt-get install -y \
        git \
    && rm -rf /var/lib/apt/lists/*

COPY ./requirements.txt /app/requirements.txt

COPY ./.env /root/.env

RUN --mount=type=secret,id=git_username \
    --mount=type=secret,id=git_token \
    GIT_USERNAME=$(cat /run/secrets/git_username) && \
    GIT_TOKEN=$(cat /run/secrets/git_token) && \
    sed -i "s/\${GIT_USERNAME}/${GIT_USERNAME}/g" requirements.txt && \
    sed -i "s/\${GIT_TOKEN}/${GIT_TOKEN}/g" requirements.txt && \
    git config --global credential.helper store && \
    echo "https://${GIT_USERNAME}:${GIT_TOKEN}@github.com" > ~/.git-credentials && \
    pip install --no-cache-dir -r requirements.txt && \
    rm ~/.git-credentials

COPY . /app

ENV nome=""
ENV ano=""

ENTRYPOINT ["sh", "-c", "python main.py \"$nome\" \"$ano\""]