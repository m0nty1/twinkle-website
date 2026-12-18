#!/bin/bash
cd "$(dirname "$0")/site" && (sleep 1 && open http://localhost:8080) & cd "$(dirname "$0")/site" && python3 -m http.server 8080
