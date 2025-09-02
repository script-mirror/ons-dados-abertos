#!/bin/bash

nome=$1
ano=$2

cmd="docker run --rm \
  -v ~/.env:/root/.env \
  -e nome=${nome} \
  -e ano=${ano}"

cmd="$cmd ons-dados-abertos"

eval $cmd