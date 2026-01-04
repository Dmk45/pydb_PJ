class Uni:
    def __init__(self, **kwargs):
        self.kwargs = kwargs    # dict of all keyword arguments
        for i in range(len(kwargs)):
            key = list(kwargs.keys())[i]
            value = list(kwargs.values())[i]
            setattr(self, key, value)

    def _get_(self, key):
        return self.kwargs.get(key)
    def getfull(self):
        return self.kwargs.items()