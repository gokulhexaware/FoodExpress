from abc import ABC, abstractmethod
class Person(ABC):
    def __init__(self, first_name="", last_name="", phone=None):
        self._first_name = first_name
        self._last_name = last_name
        self._phone = None
        if phone is not None:
            self.phone = phone
    @property
    def first_name(self):
        return self._first_name
    @first_name.setter
    def first_name(self, value):
        self._first_name = value
    @property
    def last_name(self):
        return self._last_name
    @last_name.setter
    def last_name(self, value):
        self._last_name = value
    @property
    def phone(self):
        return self._phone
    @phone.setter
    def phone(self, value):
        if value is None or not str(value).strip():
            raise ValueError("Phone must not be blank")
        self._phone = str(value).strip()
    def get_full_name(self):
        return f"{self._first_name} {self._last_name}".strip()
    @abstractmethod
    def get_role(self):
        pass
    @abstractmethod
    def describe(self):
        pass
