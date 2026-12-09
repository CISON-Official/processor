# processor



## How to run

1. ```git clone http://www.github.com:CISON-Official/processor.git```
2. ```cd processor```
3. ```uv run celery -A main worker --loglevel=info --without-gossip --without-mingle --without-heartbeat```