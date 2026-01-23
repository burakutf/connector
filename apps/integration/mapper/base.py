from abc import ABC, abstractmethod


class BaseMapper(ABC):
    """
    Given raw data from collector, map it to desired format.
    example:
    {
        "first_name": data.get("firstName"),
        "last_name": data.get("lastName"),
        "email": data.get("emailAddress"),
    }
    query_params: only email
    returns mapped data:
    {"email": data.get("emailAddress")}
    """
    @abstractmethod
    def map(self, data, query_params=None):
        raise NotImplementedError