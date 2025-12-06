from sqlalchemy import Column, Integer, String, BigInteger, Text, Index
from database import Base

class Person(Base):
    __tablename__ = 'people'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    record_id = Column(BigInteger, index=True)
    first_name = Column(String(255), index=True)
    last_name = Column(String(255), index=True)
    middle_initial = Column(String(50))
    dob = Column(String(50))
    address = Column(Text)
    city = Column(String(255))
    county = Column(String(255))
    state = Column(String(50), index=True)
    zip_code = Column(String(50))
    phone = Column(String(50), index=True)
    aka1 = Column(Text)
    aka2 = Column(Text)
    aka3 = Column(Text)
    alt_dob1 = Column(String(50))
    alt_dob2 = Column(String(50))
    alt_dob3 = Column(String(50))
    ssn = Column(String(50), index=True)
    
    __table_args__ = (
        Index('idx_name_search', 'first_name', 'last_name'),
        Index('idx_location', 'city', 'state', 'zip_code'),
    )
    
    def __repr__(self):
        return f"<Person {self.first_name} {self.last_name}>"
