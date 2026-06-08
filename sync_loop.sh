#!/bin/bash
while true
do
  docker cp one-api:/data/one-api.db /tmp/one-api.db
  sleep 30
done
