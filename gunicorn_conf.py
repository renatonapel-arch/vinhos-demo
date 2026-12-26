import os
bind = f"0.0.0.0:{os.environ.get('PORT','5006')}"
workers = 2
threads = 4
timeout = 120
accesslog = "-"
errorlog = "-"
loglevel = "info"
preload_app = True  # init_db/migração roda uma vez só, antes de abrir os 2 workers
