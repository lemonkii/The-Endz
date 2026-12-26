#!/bin/bash
# builds the city with a safety stop, printing each stage as it happens
cd "$(dirname "$0")"; timeout ${1:-100} python -u -X faulthandler city.py 2>&1 | cut -c1-260
