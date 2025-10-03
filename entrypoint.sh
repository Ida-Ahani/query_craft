#!/bin/bash

uvicorn src.app.app:app --workers $WORKER_COUNT --host 0.0.0.0 --port $PORT