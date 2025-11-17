class NotFoundCafe():
    """Custom exception for specific error handling."""
    def __init__(self):
        self.message = "Sorry, we don't have a cafe at that location."
        self.name = "Not Found"


    def dict(self):
        return {self.name:self.message}