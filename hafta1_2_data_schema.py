from dataclasses import dataclass,field
from typing import Literal

DataType = Literal["create","list","update","cancel","unknow"]
CategoryType= Literal["task","appointment","order","unknow"]
PriorityType= Literal["low","medium","high"]

@dataclass
class Entities:
    title        : str          | None = None
    date         : str          | None = None
    time         : str          | None = None
    quantity     : int          | None = None
    priority     : PriorityType | None = None
    target_query = str          | None = None

@dataclass
class ParsedData:
    data: DataType = "unknow"
    category : CategoryType = "unknow"
    entities : Entities = field(default_factory=list)
    missing_fields : list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return{
            "data":self.data,
            "category":self.category,
            "entities":{
                "title":self.entities.title,
                "date":self.entities.date,
                "time":self.entities.time,
                "quantity":self.entities.quantity,
                "priority":self.entities.priority,
                "target_query":self.entities.target_quary
            },
            "missing_fields":self.missing_fields

        }

REQUIRED_CREATE_FIELDS:dict[CategoryType, list[str]] = {
    "task":["title"],
    "appointment":["title","date","time"],
    "order":["title","quantity"],

}

def detect_missing_fields(cmd:ParsedData) -> list[str]:
    if cmd.data == "create":
        required =  REQUIRED_CREATE_FIELDS.get(cmd.category,["title"])
        missing = []
        for field_name in required:
            value = getattr(cmd.entities,field_name,None)
            if value is None or (isinstance(value,str)and not value.strip()):
                missing.append(field_name)
            return missing
        
