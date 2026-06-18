from enum import Enum

class Locale(Enum):
    ENGLISH = ("english", "eng")
    KOREAN = ("korean", "kor")
    JAPANESE = ("japanese", "jap")
    
    @property
    def full_name(self) -> str:
        return self.value[0]
    
    @property
    def abbreviation(self) -> str:
        return self.value[1]