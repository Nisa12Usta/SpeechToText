from dataclasses import dataclass,field
from typing import Literal

DataType = Literal["create","list","update","cancel","unknow"]
CategoryType= Literal["task","appointment","order","unknow"]
PriorityType= Literal["low","medium","high"]

@dataclass
class Entities:
    title        : str | None = None
    date         : str | None = None
    time         : str | None = None
    quantity     : int | None = None
    priority     : PriorityType | None = None
    target_query : str | None = None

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
                "target_query":self.entities.target_query
            },
            "missing_fields":self.missing_fields

        }

REQUIRED_CREATE_FIELDS:dict[CategoryType, list[str]] = {
    "task":["title"],
    "appointment":["title","date","time"],
    "order":["title","quantity"]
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
    if cmd.data in ("update","cancel"):
        hedef_var_mi = bool(cmd.entities.target_query and cmd.entities.target_query.strip() or bool(cmd.entities.title and cmd.entities.title.strip()))
        if hedef_var_mi:
            return []
        else:
            return ["target_query"]
    return []

def simulate_parser_examples() ->list[ParsedData]:
    examples = [
        ParsedData(data="create",category="task",entities=Entities(title="Buy groceries")),
        ParsedData(data="create",category="appointment",entities=Entities(title="Doctor's appointment",date="2023-10-15",time="14:30")),
        ParsedData(data="create",category="order",entities=Entities(title="Order books",quantity=3)),
        ParsedData(data="update",category="task",entities=Entities(target_query="Buy groceries")),
        ParsedData(data="cancel",category="appointment",entities=Entities(target_query="Doctor's appointment")),
        ParsedData(data="create",category="task",entities=Entities(title=None)),  # Missing title
        ParsedData(data="create",category="appointment",entities=Entities(title="",date=None,time=None)),  # Missing date and time
        ParsedData(data="update",category="order",entities=Entities(target_query=None)),  # Missing target_query
    ]
    for example in examples:
        example.missing_fields = detect_missing_fields(example)
    return examples

if __name__ == "__main__":
    examples = simulate_parser_examples()
    for cmd in examples:
        print(cmd.to_dict())