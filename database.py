# start of database
from obj import Uni

class ObjectDB:
    def __init__(self):
        self.storage: list[Uni] = []

    def save(self, data):
        self.storage.append(data)

    def search_by_keys(self, **kwargs) -> list[Uni]:

        matches: list[Uni] = []
        for obj in self.storage:
            if all(getattr(obj, key, None) == value for key, value in kwargs.items()):
                matches.append(obj)
        return matches

    def search_by_values(self, *values) -> list[Uni]:

        matches: list[Uni] = []
        for obj in self.storage:
            obj_values = obj.kwargs.values()
            if any(val == candidate for val in obj_values for candidate in values):
                matches.append(obj)
        return matches

    def Filter_Search(self, **kwargs) -> list[Uni] | bool:
        return True
            #sort
class super_database:
    def __init__(self, db_total: int = 1):
        for i in range(db_total):
            setattr(self, f"db_{i+1}", ObjectDB())
        self.db_list = [getattr(self, f"db_{i+1}") for i in range(db_total)]
