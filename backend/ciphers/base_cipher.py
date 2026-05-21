from abc import ABC, abstractmethod


class BaseCipher(ABC):
    @abstractmethod
    def encrypt(self, message, key):
        ...

    @abstractmethod
    def decrypt(self, ciphertext, key, *args, **kwargs):
        ...
