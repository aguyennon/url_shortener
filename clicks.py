from db import add_clicks, get_all_clicks

class ClickTracker:

    def __init__(self, flush_every):
        self.flush_every = flush_every # how many clicks between saves
        self.totals = get_all_clicks() # total count of every link, from db
        self.pending = {} # clicks that took place between last save
        self.pending_count = 0 # amount of clicks waiting to be saved



    
    def record(self, url_id):
        self.totals[url_id] = self.totals.get(url_id, 0) + 1
        self.pending[url_id] = self.pending.get(url_id, 0) + 1
        self.pending_count += 1

        if self.pending_count >= self.flush_every:
            self.flush()

    
    def flush(self):
        if not self.pending:
            return

        add_clicks(self.pending) # save new batch
        # reset 
        self.pending = {}
        self.pending_count = 0 