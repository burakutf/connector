from abc import ABC, abstractmethod

class BaseCollector(ABC):
    @abstractmethod
    def authenticate(self):
        raise NotImplementedError

    @abstractmethod
    def fetch(self):
        raise NotImplementedError

    @abstractmethod
    def normalize(self, data):
        return data
